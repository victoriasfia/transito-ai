import re
from dataclasses import dataclass

from app.processing.ctb_parser import ParsedProvision

# Valores base oficiais do Art. 258 do CTB (Lei nº 13.281/2016) e pontuação do Art. 259
SEVERITY_BASE_FINE: dict[str, float] = {
    "leve": 88.38,
    "media": 130.16,
    "grave": 195.23,
    "gravissima": 293.47,
}

SEVERITY_POINTS: dict[str, int] = {
    "leve": 3,
    "media": 4,
    "grave": 5,
    "gravissima": 7,
}

MULTIPLIER_WORDS: dict[str, int] = {
    "duas": 2,
    "2": 2,
    "três": 3,
    "tres": 3,
    "3": 3,
    "cinco": 5,
    "5": 5,
    "dez": 10,
    "10": 10,
    "vinte": 20,
    "20": 20,
    "sessenta": 60,
    "60": 60,
}

INCISO_RE = re.compile(r"^([IVXLCDM]+(?:-[A-Z])?)\s*[-–]\s*(.+)$")
PARAGRAFO_RE = re.compile(r"^(Par[áa]grafo\s+[úu]nico|§\s*\d+º?)\s*\.?\s*(.+)$", re.IGNORECASE)
INFRACAO_LINE_RE = re.compile(r"^Infra[çc][ãa]o\s*[-–:]\s*(.+)$", re.IGNORECASE)
PENALIDADE_LINE_RE = re.compile(r"^Penalidade\s*[-–:]\s*(.+)$", re.IGNORECASE)
MEDIDA_LINE_RE = re.compile(r"^Medida\s+administrativa\s*[-–:]\s*(.+)$", re.IGNORECASE)
ANNOTATION_PAREN_RE = re.compile(
    r"\s*\((?:Reda[çc][ãa]o dada|Inclu[íi]d[oa]|Alterad[oa]|Acrescid[oa]|Vig[êe]ncia|Vide)[^)]*\)\s*",
    re.IGNORECASE,
)


@dataclass
class ExtractedInfraction:
    provision_uid: str
    infraction_uid: str
    article_number: str
    article_code: str
    subdivision: str | None
    conduct_description: str
    severity: str
    points: int
    multiplier: int
    base_fine_brl: float
    final_fine_brl: float
    penalties_raw: str
    administrative_measures_raw: str | None
    is_self_suspending: bool
    category: str
    validity_status: str
    source_url: str


def _strip_annotations(text: str) -> str:
    cleaned = ANNOTATION_PAREN_RE.sub(" ", text)
    cleaned = re.sub(r"\s*Produ[çc][ãa]o de efeitos\s*$", "", cleaned, flags=re.IGNORECASE)
    cleaned = " ".join(cleaned.split()).strip()
    return cleaned.rstrip(" ;:.")


def _normalize_severity(raw_inf: str) -> str | None:
    lower = raw_inf.lower()
    if "gravíssima" in lower or "gravissima" in lower:
        return "gravissima"
    if "grave" in lower:
        return "grave"
    if "média" in lower or "media" in lower:
        return "media"
    if "leve" in lower:
        return "leve"
    return None


def _extract_multiplier(penalty_text: str) -> int:
    lower = penalty_text.lower()
    # Evita capturar multiplicador condicional de reincidência como multiplicador base
    primary_clause = lower.split("reincidência")[0]
    match = re.search(
        r"(?:\(|agravada\s+em\s+)(duas|tr[êe]s|cinco|dez|vinte|sessenta|\d+)\s*(?:\([^)]+\)\s*)?vezes",
        primary_clause,
    )
    if match:
        token = match.group(1)
        return MULTIPLIER_WORDS.get(token, int(token) if token.isdigit() else 1)
    return 1


def _detect_self_suspending(penalty_text: str) -> bool:
    lower = penalty_text.lower()
    primary_clause = lower.split("reincidência")[0]
    return "suspensão do direito de dirigir" in primary_clause


def _infer_infraction_category(conduct: str) -> str:
    lower = conduct.lower()
    if any(k in lower for k in ["velocidade", "radar"]):
        return "Velocidade"
    if any(k in lower for k in ["álcool", "psicoativa", "exame toxicológico", "art. 277"]):
        return "Álcool e Substâncias"
    if any(k in lower for k in ["estacionar", "estacionamento"]):
        return "Estacionamento"
    if any(k in lower for k in ["parar o veículo", "parada"]):
        return "Parada Irregular"
    if any(k in lower for k in ["ultrapassar", "contramão"]):
        return "Ultrapassagem"
    if any(k in lower for k in ["habilitação", "permissão para dirigir", "cnh"]):
        return "Habilitação (CNH)"
    if any(k in lower for k in ["celular", "fones"]):
        return "Uso de Celular e Atenção"
    if any(k in lower for k in ["criança", "cinto de segurança", "capacete"]):
        return "Segurança e Equipamentos"
    if any(k in lower for k in ["motocicleta", "motoneta", "ciclomotor"]):
        return "Motocicletas"
    if any(k in lower for k in ["farol", "luz baixa", "iluminação"]):
        return "Iluminação e Sinalização"
    return "Infrações de Circulação"


def extract_infractions_from_provisions(
    provisions: list[ParsedProvision],
) -> list[ExtractedInfraction]:
    """
    Extrai todas as infrações estruturadas a partir dos artigos vigentes do Capítulo XV do CTB.
    Trata infrações no caput, infrações por inciso individual, incisos agrupados e parágrafos agravados.
    """
    extracted: list[ExtractedInfraction] = []
    by_article_num: dict[str, list[ExtractedInfraction]] = {}

    for prov in provisions:
        if prov.validity_status != "vigente" or not prov.paragraphs_current:
            continue
        if not prov.chapter or "CAPÍTULO XV" not in prov.chapter.upper():
            continue

        lines = prov.paragraphs_current
        caput_raw = re.sub(
            r"^Art\.?\s*\d+(?:-[A-Z])?\s*(?:º|o|°|\.)?\s*", "", lines[0]
        )
        caput_clean = _strip_annotations(caput_raw)

        pending_incisos: list[tuple[str, str]] = []
        idx = 1

        while idx < len(lines):
            line = lines[idx]

            inc_match = INCISO_RE.match(line)
            if inc_match:
                pending_incisos.append(
                    (inc_match.group(1).upper(), _strip_annotations(inc_match.group(2)))
                )
                idx += 1
                continue

            inf_match = INFRACAO_LINE_RE.match(line)
            if inf_match:
                inf_raw = _strip_annotations(inf_match.group(1))
                penalties_raw = "Multa"
                measures_raw: str | None = None

                next_idx = idx + 1
                while next_idx < len(lines):
                    p_match = PENALIDADE_LINE_RE.match(lines[next_idx])
                    m_match = MEDIDA_LINE_RE.match(lines[next_idx])
                    if p_match:
                        penalties_raw = _strip_annotations(p_match.group(1))
                        next_idx += 1
                    elif m_match:
                        measures_raw = _strip_annotations(m_match.group(1))
                        next_idx += 1
                    else:
                        break

                # Caso especial Arts. 163 e 164 ("as mesmas previstas nos incisos do art. 162 / artigo anterior")
                if "art. 162" in inf_raw.lower() or "artigo anterior" in inf_raw.lower():
                    ref_list = by_article_num.get("162", [])
                    for ref_inf in ref_list:
                        sub = ref_inf.subdivision
                        uid = f"{prov.provision_uid}:{sub}" if sub else prov.provision_uid
                        code = f"{prov.article_heading} (c/c Art. 162, {sub})" if sub else prov.article_heading
                        conduct = f"{caput_clean} — hipótese: {ref_inf.conduct_description}"
                        item = ExtractedInfraction(
                            provision_uid=prov.provision_uid,
                            infraction_uid=uid,
                            article_number=prov.article_number,
                            article_code=code,
                            subdivision=sub,
                            conduct_description=conduct,
                            severity=ref_inf.severity,
                            points=ref_inf.points,
                            multiplier=ref_inf.multiplier,
                            base_fine_brl=ref_inf.base_fine_brl,
                            final_fine_brl=ref_inf.final_fine_brl,
                            penalties_raw=penalties_raw,
                            administrative_measures_raw=measures_raw or ref_inf.administrative_measures_raw,
                            is_self_suspending=ref_inf.is_self_suspending,
                            category=_infer_infraction_category(conduct),
                            validity_status="vigente",
                            source_url=prov.source_url,
                        )
                        extracted.append(item)
                        by_article_num.setdefault(prov.article_number, []).append(item)
                    pending_incisos.clear()
                    idx = next_idx
                    continue

                severity = _normalize_severity(inf_raw)
                if severity:
                    multiplier = _extract_multiplier(penalties_raw)
                    base_fine = SEVERITY_BASE_FINE[severity]
                    final_fine = round(base_fine * multiplier, 2)
                    self_susp = _detect_self_suspending(penalties_raw)
                    # Art. 254 (pedestre) ou infrações autossuspensivas
                    points = 0 if self_susp else SEVERITY_POINTS[severity]

                    targets = pending_incisos if pending_incisos else [(None, caput_clean)]
                    for sub_code, sub_desc in targets:
                        if sub_code:
                            full_conduct = f"{caput_clean}: {sub_desc}"
                            art_code = f"{prov.article_heading}, {sub_code}"
                            uid = f"{prov.provision_uid}:{sub_code}"
                        else:
                            full_conduct = sub_desc
                            art_code = prov.article_heading
                            uid = prov.provision_uid

                        item = ExtractedInfraction(
                            provision_uid=prov.provision_uid,
                            infraction_uid=uid,
                            article_number=prov.article_number,
                            article_code=art_code,
                            subdivision=sub_code,
                            conduct_description=full_conduct,
                            severity=severity,
                            points=points,
                            multiplier=multiplier,
                            base_fine_brl=base_fine,
                            final_fine_brl=final_fine,
                            penalties_raw=penalties_raw,
                            administrative_measures_raw=measures_raw,
                            is_self_suspending=self_susp,
                            category=_infer_infraction_category(full_conduct),
                            validity_status="vigente",
                            source_url=prov.source_url,
                        )
                        extracted.append(item)
                        by_article_num.setdefault(prov.article_number, []).append(item)

                pending_incisos.clear()
                idx = next_idx
                continue

            # Parágrafos que tipificam qualificadora/agravamento próprio (ex: Art. 252, Parágrafo único - celular)
            par_match = PARAGRAFO_RE.match(line)
            if par_match:
                par_label = re.sub(r"\s+", " ", par_match.group(1)).strip()
                par_body = _strip_annotations(par_match.group(2))
                qual_match = re.search(
                    r"infra[çc][ãa]o\s+(grav[íi]ssima|grave|m[ée]dia|leve)",
                    par_body,
                    re.IGNORECASE,
                )
                if qual_match:
                    sev = _normalize_severity(qual_match.group(1))
                    if sev:
                        base_fine = SEVERITY_BASE_FINE[sev]
                        mult = _extract_multiplier(par_body)
                        uid = f"{prov.provision_uid}:{par_label.upper().replace(' ', '_')}"
                        item = ExtractedInfraction(
                            provision_uid=prov.provision_uid,
                            infraction_uid=uid,
                            article_number=prov.article_number,
                            article_code=f"{prov.article_heading}, {par_label}",
                            subdivision=par_label,
                            conduct_description=f"{caput_clean} — {par_body}",
                            severity=sev,
                            points=SEVERITY_POINTS[sev],
                            multiplier=mult,
                            base_fine_brl=base_fine,
                            final_fine_brl=round(base_fine * mult, 2),
                            penalties_raw="Multa",
                            administrative_measures_raw=None,
                            is_self_suspending=False,
                            category=_infer_infraction_category(par_body),
                            validity_status="vigente",
                            source_url=prov.source_url,
                        )
                        extracted.append(item)
                        by_article_num.setdefault(prov.article_number, []).append(item)

            idx += 1

    return extracted
