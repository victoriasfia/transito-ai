/**
 * Sugestões iniciais exibidas na tela de boas-vindas,
 * baseadas nas dúvidas mais frequentes sobre o Código de Trânsito Brasileiro (CTB).
 */
export const SUGGESTED_QUESTIONS = [
  
  {
    id: 'celular-semaforo',
    category: 'Conduta ao Volante',
    icon: 'phone_iphone',
    title: 'Uso de celular no semáforo',
    prompt: 'Segurar ou manusear o celular com o carro parado no semáforo gera multa?',
  },
  {
    id: 'cadeirinha',
    category: 'Segurança Viária',
    icon: 'child_care',
    title: 'Transporte de crianças',
    prompt: 'Quais são as regras atuais da cadeirinha e transporte de crianças no veículo?',
  },
  {
    id: 'recurso-multa',
    category: 'Defesa e Recursos',
    icon: 'gavel',
    title: 'Como recorrer de uma multa',
    prompt: 'Como funcionam as etapas e os prazos para recorrer de uma multa de trânsito?',
  },
];

/**
 * Base simulada de conhecimento jurídico-normativo do CTB (Lei nº 9.503/1997 e atualizações).
 */
const CTB_TOPICS = [
  {
    id: 'velocidade',
    keywords: [
      'velocidade',
      'radar',
      '50%',
      '20%',
      'limite',
      'excesso',
      'correr',
      'acelerar',
      'art. 218',
      'artigo 218',
    ],
    content: `### Excesso de Velocidade no CTB

O excesso de velocidade é regulamentado pelo **Art. 218 do Código de Trânsito Brasileiro (CTB)** e divide-se em três faixas de gravidade conforme o percentual acima da máxima permitida para a via (já considerada a margem de tolerância do equipamento medidor):

| Faixa acima do limite | Natureza | Pontos | Valor da Multa | Penalidade Adicional |
| :--- | :--- | :--- | :--- | :--- |
| **Até 20%** | Média | 4 pontos | R$ 130,16 | — |
| **Acima de 20% até 50%** | Grave | 5 pontos | R$ 195,23 | — |
| **Acima de 50%** | Gravíssima (3x) | —* | **R$ 880,41** | **Suspensão imediata do direito de dirigir** |

> *Nota: Nas infrações autossuspensivas (como transitar acima de 50% do limite), instaura-se diretamente o processo administrativo de suspensão da CNH (de 2 a 8 meses, ou de 8 a 18 meses em caso de reincidência em 12 meses), não havendo cômputo de pontos para fins de acúmulo.*`,
    conciseContent: `Pelo **Art. 218, inciso III do CTB**, exceder a velocidade máxima em **mais de 50%** é infração **gravíssima com fator multiplicador 3x (R$ 880,41)** e gera **suspensão imediata do direito de dirigir** (2 a 8 meses), independentemente da pontuação acumulada na CNH. Faixas menores geram multa média (até 20% — R$ 130,16 e 4 pontos) ou grave (de 20% a 50% — R$ 195,23 e 5 pontos).`,
    sources: [
      {
        code: 'Art. 218, I, II e III do CTB',
        title: 'Transitar em velocidade superior à máxima permitida para o local',
        reference: 'Lei nº 9.503/1997 (alterada pela Lei nº 13.281/2016)',
      },
      {
        code: 'Art. 261, § 1º, II do CTB',
        title: 'Prazos de suspensão por infração autossuspensiva',
        reference: 'Lei nº 9.503/1997 (atualizada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Resolução CONTRAN nº 798/2020',
        title: 'Requisitos técnicos para fiscalização eletrônica de velocidade',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'bafometro',
    keywords: [
      'bafômetro',
      'bafometro',
      'etilômetro',
      'etilometro',
      'lei seca',
      'álcool',
      'alcool',
      'beber',
      'embriaguez',
      'recusa',
      'recusar',
      '165',
      '306',
    ],
    content: `### Lei Seca e Recusa ao Teste do Bafômetro

No Brasil vigora a política de **tolerância zero** para direção sob influência de álcool. Mesmo que o condutor **se recuse** a realizar o teste do etilômetro (bafômetro), aplica-se a infração autônoma prevista no **Art. 165-A do CTB** (cuja constitucionalidade foi confirmada pelo STF no Tema 1079):

* **Natureza da infração:** Gravíssima (com fator multiplicador **10x**).
* **Valor da multa:** **R$ 2.934,70** (em dobro — **R$ 5.869,40** — se houver reincidência em até 12 meses).
* **Penalidade administrativa:** **Suspensão do direito de dirigir por 12 meses**.
* **Medidas administrativas:** Recolhimento do documento de habilitação e retenção do veículo até a apresentação de condutor habilitado e apto.

#### Quando configura Crime de Trânsito?
Nos termos do **Art. 306 do CTB**, se a concentração for igual ou superior a **0,34 mg de álcool por litro de ar alveolar** (ou 6 dg/L de sangue), ou se sinais notórios de alteração da capacidade psicomotora forem constatados por termo próprio, vídeo ou testemunhas, configura-se **crime de trânsito**, com pena de detenção de 6 meses a 3 anos, multa e suspensão/proibição de obter habilitação.`,
    conciseContent: `A recusa ao teste do bafômetro configura infração gravíssima autônoma (**Art. 165-A do CTB**), sujeita a **multa de R$ 2.934,70 (10x)**, **suspensão da CNH por 12 meses** e retenção do veículo. Caso haja sinais visíveis de embriaguez ou medição a partir de **0,34 mg/L**, aplica-se também o crime de trânsito do **Art. 306 do CTB**.`,
    sources: [
      {
        code: 'Art. 165 e Art. 165-A do CTB',
        title: 'Dirigir sob influência de álcool e recusa ao teste de alcoolemia',
        reference: 'Lei nº 9.503/1997 (incluído pela Lei nº 13.281/2016)',
      },
      {
        code: 'Art. 306 do CTB',
        title: 'Crime de condução com capacidade psicomotora alterada',
        reference: 'Lei nº 9.503/1997 (alterado pela Lei nº 12.760/2012)',
      },
      {
        code: 'Resolução CONTRAN nº 432/2013',
        title: 'Procedimentos de fiscalização do consumo de álcool e substâncias psicoativas',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'pontuacao-cnh',
    keywords: [
      'pontos',
      'pontuação',
      'pontuacao',
      'suspensão',
      'suspensao',
      'suspensa',
      '40 pontos',
      '30 pontos',
      '20 pontos',
      'ear',
      'perder a carteira',
      'perder a cnh',
      '261',
    ],
    content: `### Limite de Pontos para Suspensão da CNH

Com a atualização trazida pela **Lei nº 14.071/2020** ao **Art. 261, inciso I do CTB**, o limite de pontos acumulados no período de **12 meses** passou a ser **escalonado**, variando conforme a quantidade de infrações **gravíssimas** cometidas pelo condutor:

* **40 pontos:** caso não conste **nenhuma** infração gravíssima nos últimos 12 meses.
* **30 pontos:** caso conste **1 (uma)** infração gravíssima nos últimos 12 meses.
* **20 pontos:** caso constem **2 (duas) ou mais** infrações gravíssimas nos últimos 12 meses.

#### Regra Especial para Motoristas Profissionais (EAR)
Condutores que exercem atividade remunerada ao veículo (**EAR** registrado na CNH) possuem o limite fixo de **40 pontos**, **independentemente** da natureza ou quantidade de infrações gravíssimas registradas, podendo ainda realizar **curso preventivo de reciclagem** ao atingir 30 pontos em 12 meses.`,
    conciseContent: `Pelo **Art. 261 do CTB** (Lei nº 14.071/2020), a CNH é suspensa ao atingir em 12 meses: **40 pontos** (sem infração gravíssima), **30 pontos** (com 1 gravíssima) ou **20 pontos** (com 2 ou mais gravíssimas). Motoristas profissionais com **EAR** têm limite fixo de **40 pontos**, independentemente de infrações gravíssimas.`,
    sources: [
      {
        code: 'Art. 261, I, a, b, c e § 5º do CTB',
        title: 'Imposição da penalidade de suspensão do direito de dirigir por pontuação',
        reference: 'Lei nº 9.503/1997 (redação dada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Art. 259 do CTB',
        title: 'Contagem de pontos por natureza da infração (Leve: 3, Média: 4, Grave: 5, Gravíssima: 7)',
        reference: 'Lei nº 9.503/1997',
      },
      {
        code: 'Resolução CONTRAN nº 723/2018',
        title: 'Processo administrativo de suspensão e cassação da CNH',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'celular',
    keywords: [
      'celular',
      'telefone',
      'smartphone',
      'semáforo',
      'semaforo',
      'sinal fechado',
      'whatsapp',
      'manusear',
      'segurar',
      'suporte',
      'gps',
      '252',
    ],
    content: `### Uso de Celular ao Volante e no Semáforo Fechado

**Sim, gera multa.** De acordo com o **Art. 252, parágrafo único do CTB**, a hipótese de dirigir utilizando o telefone celular transforma-se em **infração gravíssima** sempre que o condutor estiver **segurando** ou **manuseando** o aparelho — inclusive durante a **imobilização temporária no semáforo fechado** ou em congestionamentos.

#### Penalidades aplicáveis:
* **Segurar ou manusear o celular (Art. 252, parágrafo único):**
  * **Natureza:** Gravíssima — **7 pontos na CNH** e multa de **R$ 293,47**.
* **Usar fones nos ouvidos conectados a aparelhagem sonora ou celular (Art. 252, VI):**
  * **Natureza:** Média — **4 pontos na CNH** e multa de **R$ 130,16**.

> **E o uso de GPS no suporte?** Segundo o *Manual Brasileiro de Fiscalização de Trânsito (MBFT)*, utilizar o aparelho fixado em suporte no painel/para-brisa apenas para consulta visual de navegação (GPS), **sem manuseá-lo com o veículo em circulação**, não caracteriza infração. A rota deve ser configurada com o veículo devidamente estacionado.`,
    conciseContent: `**Sim.** Segurar ou manusear o celular mesmo parado no semáforo fechado é **infração gravíssima** (**Art. 252, parágrafo único do CTB**), gerando **7 pontos na CNH** e multa de **R$ 293,47**, pois o veículo permanece em circulação na via. O uso de GPS em suporte fixo só é permitido sem manuseio durante o deslocamento.`,
    sources: [
      {
        code: 'Art. 252, V, VI e Parágrafo Único do CTB',
        title: 'Dirigir o veículo segurando ou manuseando telefone celular',
        reference: 'Lei nº 9.503/1997 (incluído pela Lei nº 13.281/2016)',
      },
      {
        code: 'Resolução CONTRAN nº 985/2022 (MBFT)',
        title: 'Manual Brasileiro de Fiscalização de Trânsito — Ficha 763-31 / 763-32',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'cadeirinha',
    keywords: [
      'criança',
      'crianca',
      'crianças',
      'criancas',
      'cadeirinha',
      'bebê conforto',
      'bebe conforto',
      'assento de elevação',
      'assento de elevacao',
      'banco traseiro',
      '1,45',
      '10 anos',
      'art. 64',
      '168',
    ],
    content: `### Regras para Transporte de Crianças (Lei da Cadeirinha)

O **Art. 64 do CTB** (atualizado pela Lei nº 14.071/2020) e a **Resolução CONTRAN nº 819/2021** determinam que crianças com idade **inferior a 10 anos** que **não tenham atingido 1,45 m de altura** devem ser transportadas nos bancos traseiros utilizando dispositivo de retenção adequado à idade, peso e altura:

1. **Bebê conforto (conversível):** até **1 ano** de idade (ou até 13 kg, conforme limite do fabricante).
2. **Cadeirinha:** para crianças com mais de **1 ano até 4 anos** de idade (aprox. 9 a 18 kg).
3. **Assento de elevação (booster):** para crianças com mais de **4 anos até 7 anos e meio** de idade (ou até 1,45 m de altura e peso entre 15 e 36 kg), com cinto de 3 pontos.
4. **Banco traseiro com cinto de segurança:** crianças com mais de **7 anos e meio até 10 anos** que ainda não atingiram **1,45 m** de altura.

#### Penalidade por descumprimento (Art. 168 do CTB)
* **Natureza:** Infração **gravíssima** — **7 pontos** na CNH.
* **Multa:** **R$ 293,47**.
* **Medida administrativa:** Retenção do veículo até que a irregularidade seja sanada.`,
    conciseContent: `Pelo **Art. 64 do CTB** e **Resolução CONTRAN nº 819/2021**, crianças menores de **10 anos** com menos de **1,45 m** devem viajar no banco traseiro com dispositivo adequado: bebê conforto (até 1 ano), cadeirinha (1 a 4 anos), assento de elevação (4 a 7,5 anos) e cinto no banco traseiro (7,5 a 10 anos). Descumprir gera infração **gravíssima** (**Art. 168**): **R$ 293,47**, 7 pontos e retenção do veículo.`,
    sources: [
      {
        code: 'Art. 64 e Art. 168 do CTB',
        title: 'Transporte de crianças em veículos automotores e penalidade aplicável',
        reference: 'Lei nº 9.503/1997 (alterada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Resolução CONTRAN nº 819/2021',
        title: 'Regulamenta o transporte de crianças com idade inferior a 10 anos',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'recurso-multa',
    keywords: [
      'recurso',
      'recorrer',
      'defesa prévia',
      'defesa previa',
      'jari',
      'cetran',
      'anular multa',
      'cancelar multa',
      'notificação',
      'notificacao',
      'advertência',
      'advertencia',
      '280',
      '281',
      '267',
    ],
    content: `### Como Recorrer de uma Multa de Trânsito

O processo administrativo de trânsito garante o contraditório e a ampla defesa em até **três etapas**, regulamentadas pelos **Arts. 280 a 290 do CTB** e pela **Resolução CONTRAN nº 900/2022**:

1. **Defesa Prévia (Defesa da Autuação):**
   * Apresentada após receber a *Notificação de Autuação (NA)*, no prazo indicado (mínimo de **30 dias**).
   * Ideal para apontar vícios formais do auto de infração (placa, local, horário, expedição da notificação fora do prazo decadencial de 30 dias do Art. 281, § 1º, II) ou indicar o real condutor infrator.
2. **Recurso em 1ª Instância (JARI):**
   * Caso a Defesa Prévia seja indeferida (ou não apresentada), é emitida a *Notificação de Penalidade (NP)* com o boleto da multa.
   * Você pode recorrer à **JARI (Junta Administrativa de Recursos de Infrações)** no prazo mínimo de **30 dias**, sem obrigação de pagar a multa previamente para recorrer.
3. **Recurso em 2ª Instância (CETRAN / CONTRANDIFE / Colegiado Especial):**
   * Se a JARI negar o recurso, cabe recurso final em até **30 dias** da publicação/notificação da decisão.

> **Dica — Conversão em Advertência por Escrito (Art. 267 do CTB):** Para infrações de natureza **leve ou média**, caso o condutor não possua nenhuma outra infração registrada nos **últimos 12 meses**, a conversão da multa em **advertência por escrito** é automática/obrigatória pela autoridade de trânsito.`,
    conciseContent: `O processo de defesa possui 3 etapas (com prazo mínimo de **30 dias** em cada): **1) Defesa Prévia** contra a Notificação de Autuação (erros formais e indicação de condutor); **2) Recurso em 1ª instância à JARI** após a Notificação de Penalidade; e **3) Recurso em 2ª instância ao CETRAN/Colegiado**. Além disso, infrações leves ou médias sem outras multas nos últimos 12 meses devem ser convertidas em **advertência por escrito (Art. 267)**.`,
    sources: [
      {
        code: 'Arts. 280, 281, 282 e 285 do CTB',
        title: 'Julgamento das autuações, prazos decadenciais e recursos administrativos',
        reference: 'Lei nº 9.503/1997 (atualizada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Art. 267 do CTB',
        title: 'Conversão de penalidade de multa leve ou média em advertência por escrito',
        reference: 'Lei nº 9.503/1997',
      },
      {
        code: 'Resolução CONTRAN nº 900/2022',
        title: 'Consolida normas sobre padronização do processo administrativo de trânsito',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
  {
    id: 'ppd-validade',
    keywords: [
      'provisória',
      'provisoria',
      'ppd',
      'permissão para dirigir',
      'permissao para dirigir',
      'validade da cnh',
      'renovar cnh',
      'renovação',
      'renovacao',
      'vencida',
      '147',
      '148',
      '162',
    ],
    content: `### Permissão para Dirigir (PPD) e Validade da CNH

#### 1. Regras da CNH Provisória (PPD — Art. 148 do CTB)
A Permissão para Dirigir tem validade de **1 (um) ano**. Ao término desse período, a CNH definitiva será concedida desde que o permissionário **não tenha cometido** (com decisão administrativa definitiva):
* Nenhuma infração de natureza **grave** ou **gravíssima**;
* Nem seja **reincidente** em infração de natureza **média** (isto é, pode ter no máximo 1 infração média, além de leves).

#### 2. Prazos de Validade do Exame de Aptidão Física e Mental (Art. 147, § 2º)
* **10 anos:** para condutores com idade **inferior a 50 anos**;
* **5 anos:** para condutores com idade **igual ou superior a 50 anos e inferior a 70 anos**;
* **3 anos:** para condutores com idade **igual ou superior a 70 anos**.

> **CNH Vencida:** Dirigir com o exame/CNH vencida há **mais de 30 dias** constitui infração **gravíssima** (**Art. 162, V do CTB**), com multa de **R$ 293,47**, 7 pontos e retenção do veículo até apresentação de condutor habilitado.`,
    conciseContent: `Na **PPD (1 ano — Art. 148)**, o condutor perde o direito à CNH definitiva se cometer infração **grave, gravíssima** ou for **reincidente em média**. Já a validade da CNH definitiva (**Art. 147**) é de **10 anos** (< 50 anos), **5 anos** (50 a 69 anos) e **3 anos** (70+ anos). Dirigir com CNH vencida há mais de 30 dias é infração gravíssima (**Art. 162, V**).`,
    sources: [
      {
        code: 'Art. 147, § 2º e Art. 148, § 3º do CTB',
        title: 'Validade dos exames de aptidão e requisitos da Permissão para Dirigir',
        reference: 'Lei nº 9.503/1997 (alterada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Art. 162, V do CTB',
        title: 'Dirigir veículo com validade da CNH vencida há mais de 30 dias',
        reference: 'Lei nº 9.503/1997 (atualizada pela Lei nº 14.440/2022)',
      },
    ],
  },
  {
    id: 'farol-rodovia',
    keywords: [
      'farol',
      'faróis',
      'farois',
      'drl',
      'rodovia',
      'estrada',
      'luz baixa',
      'dia',
      'diurna',
      'art. 40',
      'art. 250',
    ],
    content: `### Uso do Farol Baixo em Rodovias Durante o Dia

Com a alteração promovida pela **Lei nº 14.071/2020** nos **Arts. 40, I e 250, I do CTB**, a regra do farol aceso durante o dia em rodovias ficou mais específica:

* **Quando é OBRIGATÓRIO durante o dia:**
  * Em **rodovias de pista simples** situadas **fora dos perímetros urbanos**, **apenas para veículos que NÃO possuam luz de rodagem diurna (DRL)**;
  * Em **túneis** e sob **chuva, neblina ou cerração** (para todos os veículos);
  * Para **motocicletas, motonetas, ciclomotores** e veículos de transporte coletivo em faixas exclusivas (o tempo todo).
* **Quando é DISPENSADO durante o dia:**
  * Em rodovias de **pista dupla** (com separação física central);
  * Dentro do **perímetro urbano**;
  * Em veículos equipados com **DRL (Daytime Running Light)** funcionando.

**Penalidade por descumprimento (Art. 250, I):** Infração **média** — **4 pontos** na CNH e multa de **R$ 130,16**.`,
    conciseContent: `Pelo **Art. 40, I do CTB** (Lei nº 14.071/2020), manter o farol baixo aceso durante o dia em rodovias só é obrigatório em **rodovias de pista simples fora do perímetro urbano** para veículos **sem DRL** (além de túneis, chuva/neblina e motocicletas). O descumprimento é infração **média** (**Art. 250, I**): **R$ 130,16** e 4 pontos.`,
    sources: [
      {
        code: 'Art. 40, I e § 2º do CTB',
        title: 'Normas gerais de uso de luzes em veículos e rodovias',
        reference: 'Lei nº 9.503/1997 (redação dada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Art. 250, I do CTB',
        title: 'Infração por deixar de manter acesa a luz baixa nas hipóteses legais',
        reference: 'Lei nº 9.503/1997',
      },
    ],
  },
  {
    id: 'estacionamento',
    keywords: [
      'estacionar',
      'estacionamento',
      'calçada',
      'calcada',
      'guia rebaixada',
      'vaga especial',
      'idoso',
      'pcd',
      'deficiente',
      'fila dupla',
      'guincho',
      'remoção',
      'remocao',
      '181',
      '182',
    ],
    content: `### Infrações de Estacionamento Irregular (Art. 181 do CTB)

O **Art. 181 do CTB** tipifica diversas condutas de estacionamento proibido. Quase todas preveem como medida administrativa a **remoção do veículo (guincho)**, além da multa correspondente:

* **Vagas reservadas a PcD ou Idosos sem credencial (Art. 181, XX):**
  * Natureza **gravíssima** — **7 pontos**, multa de **R$ 293,47** e remoção do veículo.
* **Sobre o passeio (calçada), faixa de pedestres, ciclovia ou ciclofaixa (Art. 181, VIII):**
  * Natureza **grave** — **5 pontos**, multa de **R$ 195,23** e remoção.
* **Em fila dupla (Art. 181, XI):**
  * Natureza **grave** — **5 pontos**, multa de **R$ 195,23** e remoção.
* **Em guia de calçada rebaixada destinada à entrada/saída de veículos (Art. 181, IX):**
  * Natureza **média** — **4 pontos**, multa de **R$ 130,16** e remoção.
* **Nas esquinas e a menos de 5 metros do bordo do alinhamento da via transversal (Art. 181, I):**
  * Natureza **média** — **4 pontos**, multa de **R$ 130,16** e remoção.`,
    conciseContent: `O **Art. 181 do CTB** pune o estacionamento irregular com multa e **remoção do veículo**: em vagas de idoso/PcD sem credencial é infração **gravíssima** (R$ 293,47 e 7 pontos); em calçada, ciclovia ou fila dupla é **grave** (R$ 195,23 e 5 pontos); e em guia rebaixada ou a menos de 5m da esquina é **média** (R$ 130,16 e 4 pontos).`,
    sources: [
      {
        code: 'Art. 181, incisos I a XX do CTB',
        title: 'Infrações por estacionamento em desacordo com o Código de Trânsito',
        reference: 'Lei nº 9.503/1997',
      },
      {
        code: 'Art. 271 do CTB',
        title: 'Regras sobre a medida administrativa de remoção do veículo',
        reference: 'Lei nº 9.503/1997',
      },
    ],
  },
  {
    id: 'ultrapassagem',
    keywords: [
      'ultrapassar',
      'ultrapassagem',
      'faixa contínua',
      'faixa continua',
      'linha amarela',
      'contramão',
      'contramao',
      'acostamento',
      '202',
      '203',
    ],
    content: `### Ultrapassagem Proibida no CTB

As ultrapassagens irregulares estão entre as infrações mais severamente punidas pelo Código de Trânsito devido ao alto risco de colisões frontais:

* **Ultrapassar pela contramão em faixa amarela contínua, curvas, aclives sem visibilidade, pontes ou faixas de pedestres (Art. 203 do CTB):**
  * **Natureza:** Gravíssima com fator multiplicador **5x**.
  * **Valor da multa:** **R$ 1.467,35** (aplica-se em dobro — **R$ 2.934,70** — em caso de reincidência em até 12 meses).
  * **Pontuação:** **7 pontos** na CNH.
* **Ultrapassar pelo acostamento ou em interseções e passagens de nível (Art. 202 do CTB):**
  * **Natureza:** Gravíssima com fator multiplicador **5x**.
  * **Valor da multa:** **R$ 1.467,35** e **7 pontos** na CNH.`,
    conciseContent: `Ultrapassar pela contramão onde houver **linha amarela contínua**, curvas, aclives sem visibilidade ou pontes (**Art. 203 do CTB**), bem como ultrapassar pelo **acostamento** (**Art. 202**), constitui infração **gravíssima (5x)** com multa de **R$ 1.467,35** e **7 pontos na CNH** (dobrada em caso de reincidência em 12 meses).`,
    sources: [
      {
        code: 'Art. 202 e Art. 203 do CTB',
        title: 'Ultrapassagem pelo acostamento e pela contramão em locais proibidos',
        reference: 'Lei nº 9.503/1997 (alterada pela Lei nº 12.971/2014)',
      },
      {
        code: 'Art. 29, IX a XI do CTB',
        title: 'Normas gerais de circulação e conduta para ultrapassagem segura',
        reference: 'Lei nº 9.503/1997',
      },
    ],
  },
  {
    id: 'motocicleta',
    keywords: [
      'moto',
      'motocicleta',
      'capacete',
      'viseira',
      'garupa',
      'corredor',
      'motociclista',
      '244',
    ],
    content: `### Normas para Condução de Motocicletas, Motonetas e Ciclomotores

O **Art. 244 do CTB** e as resoluções do CONTRAN estabelecem exigências rigorosas de segurança para motociclistas e passageiros:

* **Conduzir ou transportar passageiro sem capacete de segurança (Art. 244, I e II):**
  * **Natureza:** Gravíssima — multa de **R$ 293,47** e **suspensão direta do direito de dirigir** (infração autossuspensiva), além de retenção do veículo e recolhimento da CNH.
* **Uso incorreto da viseira ou ausência de óculos de proteção (Art. 244, X e XI):**
  * Conduzir com capacete sem viseira/óculos de proteção ou com a viseira levantada fora do padrão regulamentar passou a ser infração **média** (**4 pontos** e multa de **R$ 130,16**), conforme atualização da **Lei nº 14.071/2020**.
* **Transporte de crianças em motocicletas (Art. 244, V):**
  * É proibido transportar criança menor de **10 anos** de idade (ou sem condições de cuidar da própria segurança) em motocicleta: infração **gravíssima**, multa de **R$ 293,47** e **suspensão da CNH**.`,
    conciseContent: `Pelo **Art. 244 do CTB**, pilotar ou levar passageiro **sem capacete** (ou transportar criança menor de **10 anos**) é infração **gravíssima** com multa de **R$ 293,47** e **suspensão da CNH**. Já circular com a **viseira levantada** ou sem óculos de proteção (Art. 244, X) é infração **média** (R$ 130,16 e 4 pontos).`,
    sources: [
      {
        code: 'Art. 244, incisos I, II, V, X e XI do CTB',
        title: 'Condução de motocicleta, motoneta e ciclomotor',
        reference: 'Lei nº 9.503/1997 (atualizada pela Lei nº 14.071/2020)',
      },
      {
        code: 'Resolução CONTRAN nº 940/2022',
        title: 'Disciplina o uso de capacete para condutor e passageiro de motocicletas',
        reference: 'Conselho Nacional de Trânsito (CONTRAN)',
      },
    ],
  },
];

/**
 * Normaliza texto removendo acentos para facilitar busca por palavras-chave.
 */
function normalizeText(value = '') {
  return value
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
}

/**
 * Gera uma resposta simulada coerente e fundamentada no CTB para qualquer pergunta do usuário.
 */
export function getSimulatedCtbResponse(userMessage, options = {}) {
  const { responseStyle = 'detailed' } = options;
  const normalizedInput = normalizeText(userMessage);

  // Saudações simples
  if (/^(oi|ola|bom dia|boa tarde|boa noite|tudo bem|e ai)\b/.test(normalizedInput) && normalizedInput.length < 35) {
    return {
      content: `Olá! Sou o **TrânsitoAI**, seu assistente especializado no **Código de Trânsito Brasileiro (CTB)** e nas resoluções do **CONTRAN**.

Posso ajudar você a consultar:
* **Infrações, valores de multas e pontuação** (leves, médias, graves e gravíssimas);
* **Suspensão e cassação da CNH**, regras da PPD e validade de exames;
* **Normas de circulação e segurança** (velocidade, Lei Seca, cadeirinha, uso de celular, faróis);
* **Defesa prévia e recursos** junto à JARI e ao CETRAN.

Qual dúvida sobre legislação de trânsito você gostaria de esclarecer?`,
      sources: [
        {
          code: 'Lei nº 9.503/1997',
          title: 'Código de Trânsito Brasileiro (CTB)',
          reference: 'Compilação atualizada — Planalto / SENATRAN',
        },
      ],
    };
  }

  // Pontuação de correspondência por tópico
  let bestTopic = null;
  let bestScore = 0;

  for (const topic of CTB_TOPICS) {
    let score = 0;
    for (const kw of topic.keywords) {
      const normalizedKw = normalizeText(kw);
      if (normalizedInput.includes(normalizedKw)) {
        score += normalizedKw.length >= 6 ? 2 : 1;
      }
    }
    if (score > bestScore) {
      bestScore = score;
      bestTopic = topic;
    }
  }

  if (bestTopic && bestScore > 0) {
    return {
      content:
        responseStyle === 'concise' && bestTopic.conciseContent
          ? bestTopic.conciseContent
          : bestTopic.content,
      sources: bestTopic.sources,
    };
  }

  // Resposta padrão contextualizada para temas gerais do CTB (modo simulado)
  return {
    content: `### Orientação Geral pelo Código de Trânsito Brasileiro

Sobre sua consulta (*"${userMessage.trim().slice(0, 90)}${userMessage.trim().length > 90 ? '...' : ''}"*), no âmbito do **Código de Trânsito Brasileiro (Lei nº 9.503/1997)**, toda conduta nas vias terrestres abertas à circulação segue as normas gerais do **Capítulo III (Arts. 26 a 67)** e a tipificação de infrações do **Capítulo XV (Arts. 161 a 255)**.

Para enquadramento prático de qualquer infração no CTB, considere os parâmetros oficiais dos **Arts. 258 e 259**:

| Natureza da Infração | Pontuação | Valor Base | Observação Legal |
| :--- | :--- | :--- | :--- |
| **Leve** | 3 pontos | R$ 88,38 | Conversível em advertência (Art. 267) |
| **Média** | 4 pontos | R$ 130,16 | Conversível em advertência (Art. 267) |
| **Grave** | 5 pontos | R$ 195,23 | Não admite advertência por escrito |
| **Gravíssima** | 7 pontos | R$ 293,47 | Pode ter fator multiplicador (2x, 3x, 5x, 10x, 20x ou 60x) |

> *Nota do ambiente de demonstração:* Esta interface está operando com **respostas simuladas locais**. Experimente também perguntar sobre **excesso de velocidade**, **bafômetro (Lei Seca)**, **pontuação para suspensão da CNH**, **uso de celular no semáforo**, **cadeirinha infantil**, **farol em rodovias**, **ultrapassagem**, **estacionamento** ou **recursos de multa** para visualizar análises específicas por artigo.`,
    sources: [
      {
        code: 'Arts. 26 a 67 do CTB',
        title: 'Das Normas Gerais de Circulação e Conduta',
        reference: 'Lei nº 9.503/1997',
      },
      {
        code: 'Arts. 258 e 259 do CTB',
        title: 'Classificação das infrações, valores de multa e cômputo de pontuação',
        reference: 'Lei nº 9.503/1997 (valores atualizados pela Lei nº 13.281/2016)',
      },
    ],
  };
}
