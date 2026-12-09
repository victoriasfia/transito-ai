import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Tag

CHAPTER_RE = re.compile(r"^CAP[ÍI]TULO\s+([IVXLCDM]+(?:-[A-Z])?)\b(.*)$", re.IGNORECASE)
SECTION_RE = re.compile(r"^(?:SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O)\s+([IVXLCDM]+)\b(.*)$", re.IGNORECASE)
ARTICLE_RE = re.compile(
    r"^Art\.?\s*(\d+)(?:\s*(?:º|o|°))?(?:\s*(-[A-Z]))?\s*\.?\s*(?:-\s*)?(.*)$"
)
AMENDING_LAW_RE = re.compile(
    r"\((?:Reda[çc][ãa]o dada|Inclu[íi]d[oa]|Alterad[oa]|Acrescid[oa])\s+pela?\s+([^)]+)\)",
    re.IGNORECASE,
)
REVOKED_ONLY_RE = re.compile(
    r"^(?:Art\.?\s*\d+(?:-[A-Z])?\s*(?:º|o|°|\.)?\s*)?"
    r"(?:(?:[IVXLCDM]+(?:-[A-Z])?|\d+|[a-z]\)|§\s*\d+\s*(?:º|o|°)?|Par[áa]grafo\s+[úu]nico)\.?\s*[-–)]?\s*)?"
    r"\(\s*revogad[oa]s?(?:\s+pela?\s+[^)]+)?\s*\)[.;\s]*"
    r"(?:\([^)]*\)\s*)*(?:Produ[çc][ãa]o de efeitos|Vig[êe]ncia)?\s*$",
    re.IGNORECASE,
)
VETOED_ONLY_RE = re.compile(
    r"^(?:Art\.?\s*\d+(?:-[A-Z])?\s*(?:º|o|°|\.)?\s*)?"
    r"(?:(?:[IVXLCDM]+(?:-[A-Z])?|\d+|[a-z]\)|§\s*\d+\s*(?:º|o|°)?|Par[áa]grafo\s+[úu]nico)\.?\s*[-–)]?\s*)?"
    r"\(\s*vetado\s*\)[.;\s]*"
    r"(?:\([^)]*\)\s*)*(?:Produ[çc][ãa]o de efeitos|Vig[êe]ncia)?\s*$",
    re.IGNORECASE,
)


CHAPTER_CATEGORIES: dict[str, str] = {
    "I": "Disposições Preliminares",
    "II": "Sistema Nacional de Trânsito",
    "III": "Normas de Circulação e Conduta",
    "III-A": "Motoristas Profissionais",
    "IV": "Pedestres e Veículos Não Motorizados",
    "V": "Cidadão",
    "VI": "Educação para o Trânsito",
    "VII": "Sinalização de Trânsito",
    "VIII": "Engenharia de Tráfego",
    "IX": "Veículos",
    "X": "Veículos em Circulação Internacional",
    "XI": "Registro de Veículos",
    "XII": "Licenciamento",
    "XIII": "Condução de Escolares",
    "XIII-A": "Condução de Motofrete",
    "XIV": "Habilitação (CNH e PPD)",
    "XV": "Infrações de Trânsito",
    "XVI": "Penalidades",
    "XVII": "Medidas Administrativas",
    "XVIII": "Processo Administrativo e Recursos",
    "XIX": "Crimes de Trânsito",
    "XX": "Disposições Finais e Transitórias",
}


@dataclass
class ParsedProvision:
    provision_uid: str
    article_number: str
    article_heading: str
    chapter: str | None
    section: str | None
    category: str
    paragraphs_current: list[str] = field(default_factory=list)
    revoked_versions: list[dict[str, str]] = field(default_factory=list)
    amending_laws: list[str] = field(default_factory=list)
    validity_status: str = "vigente"  # vigente | revogado | vetado
    source_anchor: str | None = None
    source_url: str = ""
    sort_order: int = 0

    @property
    def text_current(self) -> str:
        return "\n".join(self.paragraphs_current).strip()

    @property
    def embedding_text(self) -> str:
        chap_part = f" | {self.chapter}" if self.chapter else ""
        sec_part = f" | {self.section}" if self.section else ""
        header = (
            f"[CTB - Lei nº 9.503/1997{chap_part}{sec_part} | "
            f"{self.article_heading} | Categoria: {self.category} | Status: {self.validity_status}]"
        )
        body = self.text_current or f"{self.article_heading} ({self.validity_status})"
        return f"{header}\n{body}"


def _clean_paragraph_dom(p_tag: Tag) -> tuple[str, list[str], str | None]:
    """
    Extrai texto limpo de um parágrafo <p> do Planalto:
    - Preserva `<s>º</s>` (usado incorretamente como sobrescrito ordinal no HTML do Planalto).
    - Remove e registra trechos genuinamente tachados (`<strike>`, `<del>`, `line-through`).
    - Captura âncoras HTML (`<a name="...">`) quando presentes.
    """
    anchor = None
    for a_tag in p_tag.find_all("a"):
        candidate = a_tag.get("name") or a_tag.get("id")
        if candidate and candidate.lower().startswith("art"):
            anchor = candidate
            break

    struck_snippets: list[str] = []

    # Trata tags <strike>, <s>, <del> e spans com line-through
    for tag in list(p_tag.find_all(["strike", "s", "del"])):
        raw_inner = " ".join(tag.get_text(" ", strip=True).split())
        if raw_inner in {"º", "ª", "o", "a", "°", ""}:
            # É apenas símbolo ordinal mal formatado no Word/Planalto -> mantém o caractere
            tag.unwrap()
        else:
            struck_snippets.append(raw_inner)
            tag.decompose()

    for styled in list(p_tag.find_all(style=re.compile(r"line-through", re.IGNORECASE))):
        raw_inner = " ".join(styled.get_text(" ", strip=True).split())
        if len(raw_inner) > 2:
            struck_snippets.append(raw_inner)
            styled.decompose()

    clean_text = " ".join(p_tag.get_text(" ", strip=True).split())
    # Ajusta espaçamento de ordinais como "§ 1 º" -> "§ 1º" e "Art. 1 º" -> "Art. 1º"
    clean_text = re.sub(r"(§\s*\d+)\s+(º|°)\b", r"\1º", clean_text)
    clean_text = re.sub(r"(§\s*\d+)\s+o\b", r"\1º", clean_text)
    clean_text = re.sub(r"(Art\.\s*\d+)\s+(º|°)\b", r"\1º", clean_text)
    return clean_text, struck_snippets, anchor


def _extract_amending_laws(text: str) -> list[str]:
    found = []
    for match in AMENDING_LAW_RE.finditer(text):
        law_name = " ".join(match.group(1).split()).strip(" .;")
        if law_name and law_name not in found:
            found.append(law_name)
    return found


def parse_ctb_html(html_text: str, base_url: str) -> list[ParsedProvision]:
    """
    Realiza o parsing estrutural e hierárquico do CTB compilado (Planalto),
    separando dispositivos vigentes de itens revogados ou vetados.
    """
    soup = BeautifulSoup(html_text, "lxml")
    paragraphs = soup.find_all("p")

    provisions: list[ParsedProvision] = []
    current_chapter: str | None = None
    current_category: str = "Disposições Gerais"
    current_section: str | None = None
    pending_chapter_header: str | None = None
    pending_section_header: str | None = None

    current_provision: ParsedProvision | None = None
    in_annex = False
    order_counter = 0

    def finalize_current() -> None:
        nonlocal current_provision
        if current_provision is None:
            return
        if not current_provision.paragraphs_current:
            # Se não sobrou nenhum parágrafo vigente, classifica como revogado ou vetado
            has_revoked = any(
                item.get("type") == "revogado"
                for item in current_provision.revoked_versions
            )
            current_provision.validity_status = "revogado" if has_revoked else "vetado"
        provisions.append(current_provision)
        current_provision = None

    for p_tag in paragraphs:
        text, struck_items, anchor = _clean_paragraph_dom(p_tag)
        if not text and not struck_items:
            continue

        # Interrompe antes do Anexo I (glossário extenso ao final da lei) ou trata-o separadamente
        if re.match(r"^ANEXO\s+I\b", text, re.IGNORECASE):
            finalize_current()
            in_annex = True
            break

        if in_annex:
            continue

        # Detecta cabeçalho de Capítulo (muitas vezes o título vem no <p> seguinte)
        chap_match = CHAPTER_RE.match(text)
        if chap_match:
            finalize_current()
            roman = chap_match.group(1).upper()
            rest = chap_match.group(2).strip(" -–")
            current_category = CHAPTER_CATEGORIES.get(roman, "Legislação de Trânsito")
            current_section = None
            if rest and not rest.startswith("("):
                current_chapter = f"CAPÍTULO {roman} - {rest}"
                pending_chapter_header = None
            else:
                current_chapter = f"CAPÍTULO {roman}"
                pending_chapter_header = roman
            continue

        if pending_chapter_header and not ARTICLE_RE.match(text) and text.isupper() and len(text) < 140:
            current_chapter = f"CAPÍTULO {pending_chapter_header} - {text}"
            pending_chapter_header = None
            continue
        pending_chapter_header = None

        # Detecta cabeçalho de Seção / Subseção
        sec_match = SECTION_RE.match(text)
        if sec_match:
            finalize_current()
            sec_roman = sec_match.group(1).upper()
            sec_rest = sec_match.group(2).strip(" -–")
            if sec_rest:
                current_section = f"Seção {sec_roman} - {sec_rest}"
                pending_section_header = None
            else:
                current_section = f"Seção {sec_roman}"
                pending_section_header = sec_roman
            continue

        if pending_section_header and not ARTICLE_RE.match(text) and len(text) < 120:
            current_section = f"Seção {pending_section_header} - {text}"
            pending_section_header = None
            continue
        pending_section_header = None

        # Detecta início de novo Artigo
        art_match = ARTICLE_RE.match(text)
        if art_match:
            finalize_current()
            order_counter += 1
            base_num = art_match.group(1)
            suffix = (art_match.group(2) or "").upper()
            art_num = f"{base_num}{suffix}"
            if base_num.isdigit() and int(base_num) < 10:
                ordinal_heading = f"Art. {base_num}º{suffix}"
            else:
                ordinal_heading = f"Art. {art_num}"
            resolved_anchor = anchor or f"art{art_num.lower().replace('-', '')}"
            direct_url = f"{base_url}#{resolved_anchor}"

            current_provision = ParsedProvision(
                provision_uid=f"CTB:ART-{art_num}",
                article_number=art_num,
                article_heading=ordinal_heading,
                chapter=current_chapter,
                section=current_section,
                category=current_category,
                source_anchor=resolved_anchor,
                source_url=direct_url,
                sort_order=order_counter,
            )

            for struck in struck_items:
                current_provision.revoked_versions.append(
                    {"type": "tachado", "text": struck}
                )

            for law in _extract_amending_laws(text):
                if law not in current_provision.amending_laws:
                    current_provision.amending_laws.append(law)

            if REVOKED_ONLY_RE.match(text):
                current_provision.validity_status = "revogado"
                current_provision.revoked_versions.append(
                    {"type": "revogado", "text": text}
                )
            elif VETOED_ONLY_RE.match(text):
                current_provision.validity_status = "vetado"
                current_provision.revoked_versions.append(
                    {"type": "vetado", "text": text}
                )
            else:
                current_provision.paragraphs_current.append(text)
            continue

        # Parágrafos complementares do artigo atual (incisos, §, penalidades, alíneas)
        if current_provision is not None:
            for struck in struck_items:
                current_provision.revoked_versions.append(
                    {"type": "tachado", "text": struck}
                )

            for law in _extract_amending_laws(text):
                if law not in current_provision.amending_laws:
                    current_provision.amending_laws.append(law)

            if REVOKED_ONLY_RE.match(text):
                current_provision.revoked_versions.append(
                    {"type": "revogado", "text": text}
                )
            elif VETOED_ONLY_RE.match(text):
                current_provision.revoked_versions.append(
                    {"type": "vetado", "text": text}
                )
            elif text:
                current_provision.paragraphs_current.append(text)

    finalize_current()
    return provisions
