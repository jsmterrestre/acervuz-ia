"""
Demo Acervo — Almeida & Prado Advogados Associados (Ribeirão Preto - SP).

Fonte de verdade para geração de peças fictícias usadas na demo do acervuz.ia.
Cada `Process` tem um resumo rico (usado como contexto do LLM) e uma lista de
`Doc` que serão renderizados como PDFs.

IMPORTANTE: tudo aqui é fictício. CPFs/CNPJs/CNJs têm formato válido mas não
correspondem a pessoas, empresas ou processos reais.
"""

from dataclasses import dataclass, field
from typing import Literal


# ─── Escritório ─────────────────────────────────────────────────────────────

FIRM = {
    "nome": "Almeida & Prado Advogados Associados",
    "oab_sp": "OAB/SP 12.345",
    "endereco": "Rua Barão do Amazonas, 1420, 9º andar — Centro — Ribeirão Preto/SP — CEP 14010-130",
    "telefone": "(16) 3610-8800",
    "email": "contato@almeidaprado.adv.br",
    "socios_principais": [
        "Dr. Roberto Almeida Prado — OAB/SP 98.432 (sócio-fundador, trabalhista)",
        "Dra. Eliana Prado Costa — OAB/SP 105.217 (sócia, empresarial)",
        "Dr. Marcelo Almeida Prado — OAB/SP 198.764 (sócio, cível)",
        "Dr. Henrique Vasconcellos Prado — OAB/SP 87.321 (sócio, criminal)",
    ],
}


# ─── Clientes ───────────────────────────────────────────────────────────────

@dataclass
class Client:
    slug: str              # chave interna (usada em filename e tags)
    nome_legal: str        # razão social / nome completo
    tipo: Literal["PF", "PJ"]
    cnpj_cpf: str
    endereco: str
    resumo: str            # contexto pro LLM entender quem é o cliente

CLIENTS: list[Client] = [
    Client(
        slug="fertilizantes-ribeirao",
        nome_legal="Indústria de Fertilizantes Ribeirão Ltda",
        tipo="PJ",
        cnpj_cpf="18.473.992/0001-54",
        endereco="Rodovia Anhanguera, km 310 — Distrito Industrial — Ribeirão Preto/SP",
        resumo=(
            "Indústria química de médio-grande porte, fundada em 1987, "
            "com 820 funcionários diretos. Produz fertilizantes NPK e "
            "micronutrientes para a lavoura da região. Cliente do escritório "
            "desde 2012. Alto volume de contencioso trabalhista, operação "
            "envolve exposição controlada a agentes químicos (ácido sulfúrico, "
            "amônia anidra). Produção em 3 turnos. Escritório atua preponderantemente "
            "em defesa do empregador."
        ),
    ),
    Client(
        slug="fazenda-santa-tereza",
        nome_legal="Fazenda Santa Tereza Agropecuária S/A",
        tipo="PJ",
        cnpj_cpf="09.812.436/0001-78",
        endereco="Rodovia SP-330, km 298 — Zona Rural — Sertãozinho/SP",
        resumo=(
            "Propriedade rural de 2.400 hectares, lavoura de café arábica "
            "especial, exportação via cooperativa regional. Sócios Sr. Aurélio "
            "de Castro Tereza e herdeiros. Contencioso misto: trabalhistas "
            "sazonais (safristas), disputas cíveis sobre terras, contratos de "
            "arrendamento rural. Escritório atende desde 2018."
        ),
    ),
    Client(
        slug="padarias-fornada",
        nome_legal="Cia. da Fornada Comércio de Alimentos Ltda",
        tipo="PJ",
        cnpj_cpf="27.345.910/0001-03",
        endereco="Av. Presidente Vargas, 2870 — Jardim Paulistano — Ribeirão Preto/SP",
        resumo=(
            "Rede regional de padarias premium, 14 lojas próprias + 12 "
            "franqueados no interior paulista (Ribeirão, Franca, Araraquara, "
            "São Carlos, Bauru). 340 funcionários diretos + ~200 nos franqueados. "
            "Muitos processos trabalhistas de baixo-médio valor (balconistas, "
            "padeiros, caixas) e demandas consultivas relativas à franquia."
        ),
    ),
    Client(
        slug="dr-carlos-bueno",
        nome_legal="Carlos Eduardo Bueno",
        tipo="PF",
        cnpj_cpf="148.273.569-02",
        endereco="Rua Duque de Caxias, 882 apto 1201 — Centro — Ribeirão Preto/SP",
        resumo=(
            "Médico cardiologista, CRM-SP 98.254. Clínica própria e plantões "
            "em hospital regional. Cliente PF com perfil litigioso relevante: "
            "ações contra operadoras de saúde por honorários não adimplidos "
            "e defesas em processos ético-profissionais no CRM."
        ),
    ),
    Client(
        slug="joao-ferreira",
        nome_legal="João Ferreira Mendes",
        tipo="PF",
        cnpj_cpf="327.918.442-18",
        endereco="Rua das Palmeiras, 42 — Vila Tibério — Ribeirão Preto/SP",
        resumo=(
            "Ex-motorista de caminhão, 52 anos, casado, pai de 3 filhos. "
            "Trabalhou 14 anos na Transportadora Regional Ltda como motorista "
            "carreteiro em rotas de longa distância (RP/Santos/RP, RP/Cuiabá/RP). "
            "Dispensado sem justa causa em 2024. NOTA: o escritório representa o "
            "reclamante (polo ativo) neste caso — exceção no perfil usual."
        ),
    ),
    Client(
        slug="bruno-cardoso",
        nome_legal="Bruno Cardoso de Lima",
        tipo="PF",
        cnpj_cpf="412.875.336-29",
        endereco="Rua Tibiriçá, 318 — Vila Virgínia — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 26 anos, solteiro, ensino médio incompleto, trabalhava como "
            "ajudante de pedreiro autônomo. Réu primário sem antecedentes criminais. "
            "Preso em flagrante em 03/2024 por suposto tráfico de drogas (cocaína "
            "e maconha) em via pública, no bairro Quintino Facci II. Família "
            "humilde de Ribeirão Preto. Defesa criminal assumida pelo escritório "
            "via Dr. Henrique Vasconcellos Prado."
        ),
    ),
    Client(
        slug="rogerio-marques",
        nome_legal="Rogério Marques Tavares",
        tipo="PF",
        cnpj_cpf="528.336.911-04",
        endereco="Rua Bahia, 1180 — Campos Elíseos — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 34 anos, casado, técnico em refrigeração. Réu primário sem "
            "antecedentes. Indiciado por homicídio qualificado (motivo torpe) "
            "ocorrido em 11/2022 contra antigo cunhado, em contexto de disputa "
            "patrimonial familiar envolvendo a guarda de filhos da irmã falecida. "
            "Permaneceu solto durante a instrução. Defesa criminal pelo escritório."
        ),
    ),
    Client(
        slug="leandro-pestana",
        nome_legal="Leandro Pestana Ribeiro",
        tipo="PF",
        cnpj_cpf="334.281.665-72",
        endereco="Rua Independência, 87 — Jardim Paiva — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 31 anos, separado, atendente de loja. Reincidente genérico "
            "(condenação anterior em 2019 por receptação simples — art. 180 CP, "
            "pena já cumprida em 2021). Indiciado por roubo majorado a uma "
            "drogaria no centro de Ribeirão em 05/2023, em concurso com outro "
            "agente não identificado. Defesa criminal pelo escritório, contratada "
            "após decretação da preventiva, posteriormente revogada."
        ),
    ),
    Client(
        slug="diego-pacheco",
        nome_legal="Diego Pacheco Antunes",
        tipo="PF",
        cnpj_cpf="641.728.402-55",
        endereco="Rua Saldanha Marinho, 2204 — Ipiranga — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 22 anos, solteiro, auxiliar de logística. Réu primário sem "
            "antecedentes. Preso em flagrante em 09/2023 por suposto furto "
            "qualificado (concurso de pessoas) em supermercado no bairro Ipiranga. "
            "Permaneceu preso preventivamente por 8 meses até a sentença, sendo "
            "a detração do período fato relevante para o cumprimento. Defesa "
            "criminal pelo escritório."
        ),
    ),
    Client(
        slug="osmar-bispo",
        nome_legal="Osmar Bispo de Andrade",
        tipo="PF",
        cnpj_cpf="217.554.998-31",
        endereco="Rua Eduardo Mendes, 526 — Jardim Castelo Branco — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 47 anos, separado, eletricista. Reincidente específico em "
            "crime hediondo: possui condenação transitada em julgado por estupro "
            "(CP art. 213), pena de 8 anos cumprida integralmente entre 2014 e "
            "2022 (com progressão regular). Indiciado por novo crime de estupro "
            "de vulnerável (CP art. 217-A) cometido em 02/2023. Caso socialmente "
            "sensível. Defesa criminal pelo escritório, com estratégia focada em "
            "fragilidade da prova testemunhal."
        ),
    ),
    Client(
        slug="wagner-prudente",
        nome_legal="Wagner Prudente da Costa",
        tipo="PF",
        cnpj_cpf="789.013.224-66",
        endereco="Rua Rui Barbosa, 1432 — Vila Seixas — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 29 anos, união estável, motoboy. Réu primário sem "
            "antecedentes. Indiciado por latrocínio (CP art. 157, §3º, II) "
            "ocorrido em 07/2022 em assalto a frentista de posto de combustíveis "
            "na Rod. Anhanguera. Permaneceu preso preventivamente desde a "
            "prisão em flagrante. Defesa criminal pelo escritório."
        ),
    ),
    Client(
        slug="rafael-toledo",
        nome_legal="Rafael Toledo Marins",
        tipo="PF",
        cnpj_cpf="156.448.220-87",
        endereco="Rua Padre Euclides, 645 — Vila Carvalho — Ribeirão Preto/SP",
        resumo=(
            "Acusado, 24 anos, solteiro, estudante universitário (técnico em "
            "informática, 3º semestre). Réu primário sem antecedentes, bons "
            "antecedentes sociais (estudante, mora com a mãe, sem envolvimento "
            "com organização criminosa). Preso em flagrante em 06/2024 portando "
            "pequena quantidade de maconha (38g) e cocaína (12g), em circunstâncias "
            "que indicam tráfico privilegiado (Lei 11.343/06, art. 33, §4º). "
            "Defesa criminal pelo escritório."
        ),
    ),
]


# ─── Processos / Casos ──────────────────────────────────────────────────────

@dataclass
class Doc:
    sequence: int                          # ordem cronológica no processo
    tipo: str                              # "peticao_inicial", "contestacao", ...
    autor: Literal["escritorio", "parte_contraria", "juiz", "perito", "mpt", "sindicato", "consultivo"]
    data: str                              # ISO YYYY-MM-DD
    titulo: str                            # título humano ("Petição Inicial")
    tags: list[str] = field(default_factory=list)
    instrucoes_llm: str = ""               # instruções específicas pra redação
    paginas_hint: int = 3                  # tamanho aproximado em páginas A4

@dataclass
class Process:
    slug: str                              # ex: "P1"
    cliente_slug: str                      # referência ao Client
    case_number: str                       # CNJ (formato válido fictício)
    tribunal: str                          # ex: "TRT 15ª Região — Ribeirão Preto"
    vara_ou_orgao: str                     # ex: "3ª Vara do Trabalho de Ribeirão Preto"
    natureza: str                          # "trabalhista_individual" | "trabalhista_coletiva" | "civel" | "consultivo" | ...
    polo_escritorio: Literal["ativo", "passivo", "consultivo"]
    parte_contraria_nome: str
    parte_contraria_cpf_cnpj: str
    valor_causa: str                       # ex: "R$ 87.500,00"
    resumo_caso: str                       # contexto rico pro LLM
    pedidos_ou_objeto: list[str]           # lista de pedidos ou objeto do contrato
    tese_central: str                      # argumento-chave do escritório
    materias: list[str]                    # ["horas-extras", "insalubridade", ...]
    status_atual: str
    docs: list[Doc] = field(default_factory=list)


PROCESSES: list[Process] = [

    # ═══ P1 — Fertilizantes Ribeirão: reclamatória individual José Aparecido ═══
    Process(
        slug="P1",
        cliente_slug="fertilizantes-ribeirao",
        case_number="1001234-56.2023.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="3ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_individual",
        polo_escritorio="passivo",
        parte_contraria_nome="José Aparecido Silva",
        parte_contraria_cpf_cnpj="234.918.775-30",
        valor_causa="R$ 187.450,00",
        resumo_caso=(
            "José Aparecido Silva, 48 anos, trabalhou como operador de fábrica "
            "junior na Indústria de Fertilizantes Ribeirão Ltda entre 03/2015 e "
            "11/2022, quando foi dispensado sem justa causa. Ajuizou reclamatória "
            "alegando: (i) horas extras não pagas em regime de 12x36 descaracterizado, "
            "com labor aos sábados; (ii) adicional de insalubridade em grau máximo "
            "(40%) por exposição a amônia anidra e ácido sulfúrico; (iii) rescisão "
            "indireta retroativa alegando condições insalubres não mitigadas; (iv) "
            "dano moral por suposto assédio do supervisor imediato (Sr. Adalberto "
            "Pereira). Pleiteia também reflexos em FGTS, 13º, férias e multa do art. 477 CLT."
        ),
        pedidos_ou_objeto=[
            "Horas extras e reflexos (incluindo sábados) — período 01/2019 a 11/2022",
            "Adicional de insalubridade grau máximo — todo o pacto laboral",
            "Rescisão indireta com pagamento das verbas rescisórias + multa art. 477 CLT",
            "Dano moral — R$ 30.000,00 por assédio moral",
            "Honorários advocatícios sucumbenciais 15%",
        ],
        tese_central=(
            "Defesa do empregador sustenta: (a) ausência de habitualidade nas "
            "horas extras (cartões de ponto registram labor dentro da jornada "
            "contratual, aplicação da Súmula 338 do TST); (b) adicional de "
            "insalubridade em grau médio (20%) já pago corretamente, conforme "
            "laudo pericial prévio e NR-15 Anexo 11 (agentes químicos); (c) "
            "inexistência de rescisão indireta — condições laborais adequadas, "
            "EPIs fornecidos, treinamento NR-31 registrado; (d) dano moral não "
            "configurado — ausência de provas robustas do alegado assédio, "
            "exercício regular do poder diretivo do empregador."
        ),
        materias=["horas-extras", "insalubridade", "rescisao-indireta", "dano-moral", "assedio-moral"],
        status_atual="Sentença de 1ª instância parcialmente procedente (reconheceu horas extras parciais e insalubridade grau médio). Em fase de recurso ordinário do reclamante.",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2023-03-14",
                "Petição Inicial — Reclamação Trabalhista",
                tags=["horas-extras", "insalubridade", "rescisao-indireta", "dano-moral"],
                instrucoes_llm=(
                    "Redija do ponto de vista do reclamante (João do Patrocínio, "
                    "advogado do reclamante). Inclua qualificação completa, dos fatos "
                    "(história do vínculo), do direito (citando CLT arts. 59, 193, 483, "
                    "Súmula 85 e 264 TST), dos pedidos (todos os pedidos listados), "
                    "valor da causa e requerimentos finais."
                ),
                paginas_hint=6),
            Doc(2, "contestacao", "escritorio", "2023-05-22",
                "Contestação",
                tags=["horas-extras", "insalubridade", "poder-diretivo", "sumula-338-tst"],
                instrucoes_llm=(
                    "Redija contestação do empregador pelo escritório Almeida & Prado. "
                    "Seções: preliminar (inépcia parcial da inicial por indeterminação "
                    "do pedido de dano moral), mérito (tese central completa), "
                    "impugnação específica a cada pedido, protesto por prova pericial "
                    "técnica e testemunhal, pedido de improcedência total. Cite CLT "
                    "art. 818, Súmula 338 TST (ônus da prova), Súmula 437 TST "
                    "(insalubridade), e Súmula 85 TST sobre compensação. "
                    "USE O TERMO EXATO 'ausência de habitualidade' ao discutir horas extras."
                ),
                paginas_hint=7),
            Doc(3, "replica", "parte_contraria", "2023-06-18",
                "Réplica à Contestação",
                tags=["horas-extras", "insalubridade"],
                instrucoes_llm="Réplica do reclamante refutando a contestação. Mais curto, objetivo.",
                paginas_hint=3),
            Doc(4, "ata_audiencia", "juiz", "2023-09-10",
                "Ata de Audiência de Instrução",
                tags=["audiencia", "prova-testemunhal"],
                instrucoes_llm=(
                    "Ata formal da audiência de instrução. Inclua qualificação das "
                    "partes, advogados presentes, tentativa de conciliação frustrada, "
                    "resumos dos depoimentos pessoais e de 2 testemunhas (uma de "
                    "cada parte), designação de perícia técnica, encerramento."
                ),
                paginas_hint=3),
            Doc(5, "sentenca", "juiz", "2024-02-03",
                "Sentença",
                tags=["sentenca", "procedencia-parcial"],
                instrucoes_llm=(
                    "Sentença do MM. Juiz do Trabalho. Relatório sintético, "
                    "fundamentação ampla: (a) reconhece horas extras SOMENTE "
                    "aos sábados (rejeitando alegação de 12x36 descaracterizado), "
                    "(b) confirma insalubridade em grau MÉDIO (20%), não máximo, "
                    "(c) rejeita rescisão indireta (mantém dispensa sem justa "
                    "causa), (d) rejeita dano moral (provas insuficientes). "
                    "Dispositivo com condenação parcial. Honorários 10%. "
                    "Prazo recursal."
                ),
                paginas_hint=5),
            Doc(6, "recurso_ordinario", "parte_contraria", "2024-03-01",
                "Recurso Ordinário do Reclamante",
                tags=["recurso-ordinario", "horas-extras", "rescisao-indireta"],
                instrucoes_llm=(
                    "Recurso ordinário do reclamante pedindo reforma da sentença "
                    "quanto a: horas extras (pede reconhecimento do regime "
                    "12x36 descaracterizado), insalubridade (pede grau máximo), "
                    "rescisão indireta e dano moral. Argumenta cerceamento de "
                    "defesa parcial e errônea valoração da prova testemunhal."
                ),
                paginas_hint=5),
            Doc(7, "contrarrazoes", "escritorio", "2024-03-20",
                "Contrarrazões ao Recurso Ordinário",
                tags=["contrarrazoes", "sumula-338-tst", "poder-diretivo"],
                instrucoes_llm=(
                    "Contrarrazões do empregador defendendo a sentença. Reforça "
                    "a tese da ausência de habitualidade, a correta aplicação da "
                    "Súmula 338 do TST, e a limitação do adicional de insalubridade "
                    "ao período de exposição comprovado (Súmula 437 TST). Pede "
                    "manutenção integral da sentença."
                ),
                paginas_hint=4),
        ],
    ),

    # ═══ P2 — Fertilizantes: ação coletiva do Sindicato dos Químicos ═══
    Process(
        slug="P2",
        cliente_slug="fertilizantes-ribeirao",
        case_number="1002987-12.2022.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="1ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_coletiva",
        polo_escritorio="passivo",
        parte_contraria_nome="Sindicato dos Trabalhadores na Indústria Química e Farmacêutica de Ribeirão Preto e Região",
        parte_contraria_cpf_cnpj="62.391.847/0001-22",
        valor_causa="R$ 2.400.000,00",
        resumo_caso=(
            "Ação coletiva proposta pelo Sindicato dos Químicos em face da "
            "Fertilizantes Ribeirão, pleiteando adicional de insalubridade "
            "em grau máximo (40%) para toda a classe de operadores de fábrica "
            "(aproximadamente 180 funcionários), retroativo a 2017. Fundamenta-se "
            "em perícia técnica realizada em ação individual anterior. Empresa, "
            "representada pelo escritório, sustenta enquadramento em grau médio "
            "com base em laudo técnico próprio e adoção de EPIs eficazes."
        ),
        pedidos_ou_objeto=[
            "Adicional de insalubridade em grau máximo (40%) para 180 operadores de fábrica",
            "Pagamento retroativo desde 01/2017",
            "Reflexos em férias + 1/3, 13º salário, FGTS, repouso semanal",
            "Obrigação de fazer: implementação de medidas adicionais de proteção",
        ],
        tese_central=(
            "Defesa sustenta que o laudo técnico apresentado pelo sindicato é "
            "parcial e não reflete as condições efetivamente presentes no "
            "ambiente laboral após modernização da planta em 2018. Aponta-se "
            "para redução mensurável da exposição química por adoção de sistema "
            "fechado de dosagem (implantado em 2019) e programa de EPIs "
            "conformes NR-6, além de treinamento obrigatório NR-31 e NR-20. "
            "Súmula 448 do TST aplicada quanto ao enquadramento pelo laudo "
            "oficial. Impugnação da retroatividade — Súmula 293 TST sobre "
            "objeto limitado."
        ),
        materias=["insalubridade", "acao-coletiva", "sindicato", "sumula-448-tst"],
        status_atual="Acórdão do TRT parcialmente favorável ao sindicato (reconheceu grau máximo a partir de 2020, não retroativo a 2017). Recurso de Revista interposto pela empresa no TST.",
        docs=[
            Doc(1, "peticao_inicial", "sindicato", "2022-08-05",
                "Petição Inicial — Ação Coletiva",
                tags=["insalubridade", "acao-coletiva"],
                instrucoes_llm="Redija a inicial da ação coletiva sindical pleiteando insalibridade grau máximo. Inclua lista genérica de substituídos, fundamentos (NR-15 anexos 11 e 13).",
                paginas_hint=7),
            Doc(2, "contestacao", "escritorio", "2022-10-14",
                "Contestação",
                tags=["insalubridade", "sumula-448-tst", "nr-15"],
                instrucoes_llm=(
                    "Contestação do empregador. Tese central integral. Cite "
                    "Súmula 448 TST (laudo oficial prevalece sobre particular), "
                    "Súmula 293 TST, e OJ 278 SDI-1 sobre limitação ao período "
                    "de exposição. Protesto por nova perícia."
                ),
                paginas_hint=6),
            Doc(3, "sentenca", "juiz", "2023-05-22",
                "Sentença",
                tags=["sentenca", "improcedente"],
                instrucoes_llm="Sentença julgou improcedentes os pedidos acolhendo a tese empresarial. Relatório + fundamentação + dispositivo.",
                paginas_hint=4),
            Doc(4, "recurso_ordinario", "sindicato", "2023-06-15",
                "Recurso Ordinário do Sindicato",
                tags=["recurso-ordinario"],
                instrucoes_llm="Recurso do sindicato pedindo reforma da sentença, argumentando cerceamento de defesa e valoração incorreta do laudo.",
                paginas_hint=5),
            Doc(5, "acordao_trt", "juiz", "2023-12-11",
                "Acórdão do TRT 15ª Região",
                tags=["acordao", "procedencia-parcial"],
                instrucoes_llm=(
                    "Acórdão da 4ª Turma do TRT-15 reformando parcialmente a "
                    "sentença. Reconhece grau máximo mas apenas a partir de "
                    "07/2020 (não retroativo como pedido). Mantém improcedência "
                    "dos demais. Ementa + relatório + voto + acórdão."
                ),
                paginas_hint=5),
            Doc(6, "recurso_revista", "escritorio", "2024-01-19",
                "Recurso de Revista",
                tags=["recurso-revista", "sumula-448-tst"],
                instrucoes_llm=(
                    "Recurso de Revista interposto pela empresa. Prequestionamento "
                    "da Súmula 448 TST, violação do art. 195 CLT, divergência "
                    "jurisprudencial. Pede reforma do acórdão para restabelecer "
                    "a sentença de improcedência."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P3 — Fertilizantes: ACP do MPT ═══
    Process(
        slug="P3",
        cliente_slug="fertilizantes-ribeirao",
        case_number="1005641-89.2024.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="2ª Vara do Trabalho de Ribeirão Preto",
        natureza="acao_civil_publica",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Trabalho — PRT 15ª Região",
        parte_contraria_cpf_cnpj="26.989.715/0004-83",
        valor_causa="R$ 5.000.000,00 (danos morais coletivos)",
        resumo_caso=(
            "Ação Civil Pública do MPT contra a Fertilizantes Ribeirão por "
            "supostas irregularidades em NR-15 (insalubridade) e NR-20 "
            "(inflamáveis/combustíveis). Inquérito Civil iniciado em 2023 "
            "a partir de denúncia anônima. Pede condenação em obrigações "
            "de fazer (adequação das instalações e EPIs) e dano moral "
            "coletivo. Empresa negociando TAC."
        ),
        pedidos_ou_objeto=[
            "Obrigação de fazer: adequação integral a NR-15 Anexo 11 e NR-20",
            "Obrigação de fazer: PPRA/LTCAT atualizados semestralmente",
            "Dano moral coletivo — R$ 5.000.000,00",
            "Multa diária de R$ 10.000,00 por descumprimento",
        ],
        tese_central=(
            "Defesa aponta: (a) conformidade substantiva já existente — programa "
            "PPRA/LTCAT regular, PCMSO, CIPA funcional; (b) medidas de proteção "
            "implementadas proativamente após auditoria interna de 2022; (c) "
            "proposta de TAC como forma de pacificar o conflito. Estratégia: "
            "negociar TAC robusto para encerrar a ACP sem condenação judicial."
        ),
        materias=["acao-civil-publica", "mpt", "nr-15", "nr-20", "tac"],
        status_atual="Em fase de instrução. Negociação de TAC em curso.",
        docs=[
            Doc(1, "peticao_inicial", "mpt", "2024-04-08",
                "Petição Inicial — Ação Civil Pública",
                tags=["acp", "mpt", "nr-15", "nr-20"],
                instrucoes_llm="ACP do MPT com pedidos amplos de obrigação de fazer e dano moral coletivo.",
                paginas_hint=6),
            Doc(2, "contestacao", "escritorio", "2024-06-02",
                "Contestação",
                tags=["acp", "compliance", "tac"],
                instrucoes_llm="Contestação empresarial focada em comprovação de conformidade e sinalização de abertura para TAC.",
                paginas_hint=5),
            Doc(3, "laudo_pericial", "perito", "2024-09-17",
                "Laudo Pericial",
                tags=["pericia", "nr-15", "insalubridade"],
                instrucoes_llm="Laudo de perito judicial engenheiro de segurança. Conclusões mistas: alguns pontos conformes, outros com recomendações. Tom técnico.",
                paginas_hint=5),
            Doc(4, "proposta_tac", "escritorio", "2024-11-25",
                "Proposta de Termo de Ajustamento de Conduta",
                tags=["tac", "acordo", "compliance"],
                instrucoes_llm=(
                    "Proposta de TAC elaborada pelo escritório. Cláusulas "
                    "de: cronograma de adequações (12 meses), multa em caso "
                    "de descumprimento, afastamento do pedido de dano moral "
                    "coletivo, compromisso de auditoria semestral."
                ),
                paginas_hint=4),
        ],
    ),

    # ═══ C1 — Fertilizantes: contrato de fornecimento consultivo ═══
    Process(
        slug="C1",
        cliente_slug="fertilizantes-ribeirao",
        case_number="CONSULT-2024-FR-001",
        tribunal="—",
        vara_ou_orgao="Consultivo (não judicial)",
        natureza="consultivo",
        polo_escritorio="consultivo",
        parte_contraria_nome="Cooperativa Agrícola do Vale do Pardo",
        parte_contraria_cpf_cnpj="71.847.209/0001-65",
        valor_causa="R$ 12.000.000,00/ano (objeto do contrato)",
        resumo_caso=(
            "Contrato anual de fornecimento de fertilizantes NPK customizados "
            "entre a Fertilizantes Ribeirão e a Cooperativa Agrícola do Vale "
            "do Pardo, incluindo cláusula de não-concorrência regional "
            "(municípios de RP, Sertãozinho, Cravinhos, Jaboticabal e Barretos) "
            "com vigência de 24 meses após o término do contrato."
        ),
        pedidos_ou_objeto=[
            "Fornecimento anual de 18.000 toneladas de fertilizante NPK",
            "Cláusula de não-concorrência regional (municípios especificados)",
            "Foro de eleição: comarca de Ribeirão Preto",
            "Cláusula compromissória — arbitragem Câmara Arbitral do IACSP",
        ],
        tese_central="Modelo contratual com cláusula de não-concorrência ponderada (proporcional ao objeto, tempo de 24 meses, limite geográfico claro), validade à luz dos arts. 421 e 422 CC e jurisprudência do STJ (REsp 1.203.381/ES).",
        materias=["contrato-fornecimento", "nao-concorrencia", "arbitragem"],
        status_atual="Vigente. Revisão anual concluída em 2024.",
        docs=[
            Doc(1, "contrato", "consultivo", "2024-01-15",
                "Contrato de Fornecimento de Fertilizantes",
                tags=["contrato", "nao-concorrencia", "fornecimento"],
                instrucoes_llm=(
                    "Contrato completo com preâmbulo, objeto, preço, entrega, "
                    "qualidade, garantias, cláusula de não-concorrência "
                    "REGIONAL detalhada (listando municípios), cláusula "
                    "compromissória, foro de eleição. Use a formatação "
                    "clássica com 'CLÁUSULA PRIMEIRA — DO OBJETO' etc."
                ),
                paginas_hint=8),
            Doc(2, "parecer", "escritorio", "2024-11-10",
                "Parecer Jurídico — Revisão Anual do Contrato",
                tags=["parecer", "revisao-contratual", "nao-concorrencia"],
                instrucoes_llm=(
                    "Parecer jurídico do escritório analisando a validade e "
                    "ajustes recomendados nas cláusulas do contrato, com "
                    "foco em cláusula de não-concorrência e seu alcance "
                    "proporcional à luz do art. 421 CC."
                ),
                paginas_hint=4),
        ],
    ),

    # ═══ P4 — Fazenda: desapropriação pela DERSA ═══
    Process(
        slug="P4",
        cliente_slug="fazenda-santa-tereza",
        case_number="1009823-45.2023.8.26.0506",
        tribunal="TJSP — Comarca de Sertãozinho",
        vara_ou_orgao="2ª Vara Cível de Sertãozinho",
        natureza="civel_desapropriacao",
        polo_escritorio="passivo",
        parte_contraria_nome="DERSA — Desenvolvimento Rodoviário S.A.",
        parte_contraria_cpf_cnpj="62.464.477/0001-04",
        valor_causa="R$ 3.800.000,00 (oferta inicial da DERSA)",
        resumo_caso=(
            "Ação de desapropriação por utilidade pública movida pela DERSA "
            "atingindo faixa de 8,4 hectares da Fazenda Santa Tereza para "
            "duplicação da SP-330 (km 298-302). Área atingida inclui lavoura "
            "produtiva de café arábica em plena produção. Oferta inicial da "
            "DERSA considerada aquém do valor de mercado. Escritório contesta "
            "o valor pedindo justa indenização compreendendo imóvel, benfeitorias, "
            "lucros cessantes e impacto no acesso remanescente."
        ),
        pedidos_ou_objeto=[
            "Impugnação do valor da oferta (R$ 3,8 mi) — justo seria R$ 8,2 mi",
            "Inclusão de lucros cessantes pela perda da produção (15 anos de café em produção)",
            "Indenização por desvalorização do remanescente pela passagem da rodovia",
            "Honorários advocatícios 20% sobre diferença entre oferta e sentença",
        ],
        tese_central=(
            "Justa indenização prevista no art. 5º XXIV CF deve compreender valor "
            "pleno do imóvel (valor de mercado + benfeitorias reprodutivas), "
            "lucros cessantes pela lavoura em plena produção (15 anos de ciclo "
            "remanescente), e desvalorização do remanescente. Jurisprudência "
            "STJ Súmula 56 e Tema 184 STF."
        ),
        materias=["desapropriacao", "justa-indenizacao", "lucros-cessantes"],
        status_atual="Laudo pericial apresentado (R$ 7,8 mi). Aguarda sentença.",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2023-02-20",
                "Petição Inicial — Ação de Desapropriação",
                tags=["desapropriacao", "dersa"],
                instrucoes_llm="Inicial da DERSA com oferta de R$ 3,8 mi, descrição técnica da área, pedido de imissão na posse.",
                paginas_hint=5),
            Doc(2, "contestacao", "escritorio", "2023-04-18",
                "Contestação",
                tags=["desapropriacao", "justa-indenizacao", "lucros-cessantes"],
                instrucoes_llm=(
                    "Contestação com tese central. Cite Súmula 56 STJ "
                    "(lucros cessantes), Súmula 164 STJ (valor atualizado), "
                    "e Tema 184 STF (justa indenização)."
                ),
                paginas_hint=5),
            Doc(3, "laudo_pericial", "perito", "2024-03-28",
                "Laudo de Avaliação Pericial",
                tags=["pericia", "avaliacao", "desapropriacao"],
                instrucoes_llm="Laudo de perito engenheiro agrônomo/avaliador. Detalha metodologia (comparativo + renda) e conclui valor R$ 7,8 mi. Incluir quadros de cálculo.",
                paginas_hint=6),
            Doc(4, "contestacao_laudo", "parte_contraria", "2024-04-30",
                "Impugnação ao Laudo Pericial pela DERSA",
                tags=["desapropriacao", "pericia"],
                instrucoes_llm="DERSA impugna o laudo, pedindo complementação. Tom formal, sem novos fatos relevantes.",
                paginas_hint=3),
        ],
    ),

    # ═══ P5 — Fazenda: Pedro Nascimento (safrista) ═══
    Process(
        slug="P5",
        cliente_slug="fazenda-santa-tereza",
        case_number="1003456-78.2024.5.15.0039",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="Vara do Trabalho de Sertãozinho",
        natureza="trabalhista_individual",
        polo_escritorio="passivo",
        parte_contraria_nome="Pedro Nascimento Souza",
        parte_contraria_cpf_cnpj="518.273.944-11",
        valor_causa="R$ 64.800,00",
        resumo_caso=(
            "Pedro Nascimento, 39 anos, foi contratado como safrista (colhedor "
            "de café) pela Fazenda Santa Tereza em 4 safras consecutivas (2020, "
            "2021, 2022, 2023), por períodos de ~90 dias cada. Alega vínculo "
            "empregatício continuado e pleiteia reconhecimento como empregado "
            "permanente, com todas as verbas decorrentes. Escritório defende "
            "validade da contratação por safra (Lei 5.889/73, art. 14)."
        ),
        pedidos_ou_objeto=[
            "Reconhecimento de vínculo empregatício permanente desde 2020",
            "Anotação retroativa em CTPS",
            "Horas extras — alega jornada de 10h/dia durante safra",
            "Adicional de periculosidade por manipulação de defensivos",
            "FGTS sobre todo o período",
            "Dano moral pela informalidade — R$ 15.000,00",
        ],
        tese_central=(
            "Defesa sustenta validade integral da contratação safrista nos "
            "termos do art. 14 da Lei 5.889/73, com registro individual de "
            "cada safra, ausência de continuidade pretendida pelas partes, "
            "pagamento regular de salário proporcional + reflexos em FGTS "
            "específicos de cada contrato. Trata-se de modalidade típica "
            "rural, distinta do contrato por prazo indeterminado. "
            "Súmula 27 TST e Lei 5.889/73."
        ),
        materias=["safrista", "vinculo-empregaticio", "contrato-rural", "lei-5889-73"],
        status_atual="Sentença improcedente quanto ao vínculo; reconheceu apenas horas extras parciais. Recurso ordinário do reclamante.",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2024-02-05",
                "Petição Inicial",
                tags=["vinculo-empregaticio", "safrista"],
                instrucoes_llm="Reclamante alega vínculo continuado entre as safras, fraude no contrato temporário.",
                paginas_hint=4),
            Doc(2, "contestacao", "escritorio", "2024-04-10",
                "Contestação",
                tags=["safrista", "lei-5889-73", "contrato-rural"],
                instrucoes_llm=(
                    "Contestação do empregador rural. USAR O TERMO EXATO "
                    "'natureza temporária da contratação' e citar art. 14 "
                    "da Lei 5.889/73, Súmula 27 TST."
                ),
                paginas_hint=4),
            Doc(3, "replica", "parte_contraria", "2024-05-03",
                "Réplica",
                tags=["safrista"],
                instrucoes_llm="Réplica curta refutando a contestação.",
                paginas_hint=2),
            Doc(4, "sentenca", "juiz", "2024-09-20",
                "Sentença",
                tags=["sentenca", "improcedente", "safrista"],
                instrucoes_llm=(
                    "Sentença acolhendo tese empresarial quanto ao vínculo "
                    "(improcedente); condenando apenas horas extras em 30% do "
                    "pedido. Fundamentação baseada em art. 14 Lei 5.889/73."
                ),
                paginas_hint=4),
            Doc(5, "recurso_ordinario", "parte_contraria", "2024-10-15",
                "Recurso Ordinário do Reclamante",
                tags=["recurso-ordinario", "vinculo-empregaticio"],
                instrucoes_llm="Recurso do reclamante insistindo na fraude ao contrato temporário.",
                paginas_hint=3),
        ],
    ),

    # ═══ C2 — Fazenda: arrendamento rural ═══
    Process(
        slug="C2",
        cliente_slug="fazenda-santa-tereza",
        case_number="CONSULT-2024-FST-002",
        tribunal="—",
        vara_ou_orgao="Consultivo",
        natureza="consultivo",
        polo_escritorio="consultivo",
        parte_contraria_nome="Agropecuária Vale Verde Ltda",
        parte_contraria_cpf_cnpj="33.127.644/0001-90",
        valor_causa="R$ 1.800.000,00/ano",
        resumo_caso=(
            "Contrato de arrendamento rural de 680 hectares para cultivo de "
            "cana, com prazo de 10 anos e preço fixado em sacas de açúcar "
            "por hectare/ano. Controvérsia sobre reajuste em razão da oscilação "
            "do preço do commodity. Arrendatária (Vale Verde) pretende reajuste "
            "pelo IGPM; arrendadora (Fazenda) sustenta manutenção da indexação "
            "em commodity. Escritório elabora notificação extrajudicial e parecer."
        ),
        pedidos_ou_objeto=[
            "Manutenção da indexação em sacas de açúcar (preço-base Consecana)",
            "Rejeição da aplicação do IGPM como índice de reajuste",
            "Negociação extrajudicial antes de eventual ação consignatória",
        ],
        tese_central="Art. 95-VIII do Estatuto da Terra (Lei 4.504/64) e Decreto 59.566/66 permitem indexação em produto agrícola. Não há imposição de IGPM pela legislação vigente, sendo a indexação em commodity válida e oponível.",
        materias=["arrendamento-rural", "estatuto-terra", "reajuste-commodity"],
        status_atual="Notificação extrajudicial emitida, negociação em curso.",
        docs=[
            Doc(1, "contrato", "consultivo", "2020-08-15",
                "Contrato de Arrendamento Rural",
                tags=["contrato", "arrendamento-rural", "estatuto-terra"],
                instrucoes_llm=(
                    "Contrato de arrendamento rural típico, cláusulas completas, "
                    "com indexação em sacas de açúcar. Cite Lei 4.504/64 e "
                    "Decreto 59.566/66."
                ),
                paginas_hint=7),
            Doc(2, "notificacao", "escritorio", "2024-08-22",
                "Notificação Extrajudicial",
                tags=["notificacao", "arrendamento-rural", "reajuste"],
                instrucoes_llm="Notificação extrajudicial da arrendadora via escritório rejeitando pretensão de reajuste em IGPM.",
                paginas_hint=3),
            Doc(3, "parecer", "escritorio", "2024-09-12",
                "Parecer Jurídico — Indexação do Arrendamento",
                tags=["parecer", "arrendamento-rural", "commodity"],
                instrucoes_llm="Parecer analítico sobre a validade da indexação em commodity à luz do Estatuto da Terra.",
                paginas_hint=4),
        ],
    ),

    # ═══ P6 — Padarias: Maria dos Santos (balconista) ═══
    Process(
        slug="P6",
        cliente_slug="padarias-fornada",
        case_number="1007234-91.2024.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="5ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_individual",
        polo_escritorio="passivo",
        parte_contraria_nome="Maria dos Santos Oliveira",
        parte_contraria_cpf_cnpj="687.219.334-50",
        valor_causa="R$ 42.300,00",
        resumo_caso=(
            "Maria dos Santos, 31 anos, trabalhou como balconista/atendente "
            "na loja Cia. da Fornada unidade Jardim Paulistano entre 08/2021 "
            "e 04/2024. Alega: horas extras não pagas (jornada efetiva de "
            "9h, contrato de 8h), DSR dobrado, dano moral por alegado "
            "constrangimento público pelo supervisor. Empresa defende validade "
            "do banco de horas e ausência de conduta vexatória."
        ),
        pedidos_ou_objeto=[
            "Horas extras com reflexos",
            "DSR em dobro",
            "Dano moral — R$ 20.000,00",
            "Multas do art. 467 e 477 CLT",
        ],
        tese_central=(
            "Defesa: (a) banco de horas regularmente pactuado em norma "
            "coletiva (CCT dos Empregados no Comércio), com compensação "
            "comprovada (pontos eletrônicos juntados); (b) DSR já pago e "
            "refletido nas demais verbas; (c) dano moral afastado por "
            "ausência de conduta vexatória — exercício regular do poder "
            "diretivo, testemunhas neutras."
        ),
        materias=["horas-extras", "banco-horas", "dano-moral", "poder-diretivo", "dsr"],
        status_atual="Acordo homologado na audiência inaugural (50% dos pedidos).",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2024-05-18",
                "Petição Inicial",
                tags=["horas-extras", "dano-moral", "dsr"],
                instrucoes_llm="Reclamante balconista alegando horas extras habituais e assédio. Inicial padrão de reclamatória individual.",
                paginas_hint=4),
            Doc(2, "contestacao", "escritorio", "2024-07-03",
                "Contestação",
                tags=["horas-extras", "banco-horas", "poder-diretivo"],
                instrucoes_llm=(
                    "Contestação do escritório. USE O TERMO EXATO 'ausência "
                    "de habitualidade' e também 'poder diretivo do empregador'. "
                    "Cite Súmula 338 TST, Súmula 85 TST sobre banco de horas."
                ),
                paginas_hint=5),
            Doc(3, "ata_audiencia", "juiz", "2024-08-12",
                "Ata de Audiência — Conciliação",
                tags=["audiencia", "conciliacao"],
                instrucoes_llm="Ata de audiência inaugural com tentativa de conciliação exitosa. Propõem acordo de 50% do pedido principal.",
                paginas_hint=2),
            Doc(4, "termo_acordo", "juiz", "2024-08-12",
                "Termo de Acordo Homologado",
                tags=["acordo", "transacao"],
                instrucoes_llm="Termo de acordo detalhando valor, parcelamento, cláusula de quitação geral e ampla. Homologação judicial.",
                paginas_hint=3),
        ],
    ),

    # ═══ P7 — Padarias: Antonio Rosa (padeiro) ═══
    Process(
        slug="P7",
        cliente_slug="padarias-fornada",
        case_number="1008567-23.2024.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="2ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_individual",
        polo_escritorio="passivo",
        parte_contraria_nome="Antonio Rosa da Silva",
        parte_contraria_cpf_cnpj="419.827.334-08",
        valor_causa="R$ 58.100,00",
        resumo_caso=(
            "Antonio Rosa, 44 anos, padeiro-chefe na unidade Cia. da Fornada "
            "Vila Virgínia entre 06/2018 e 02/2024. Abandonou o emprego após "
            "dispensa verbal pelo gerente. Pleiteia rescisão indireta com "
            "todas as verbas, adicional noturno integral, e dano moral. "
            "Empresa sustenta justa causa por abandono de emprego configurado."
        ),
        pedidos_ou_objeto=[
            "Rescisão indireta com todas as verbas",
            "Adicional noturno integral sobre a jornada",
            "Dano moral — R$ 25.000,00",
            "Multa do art. 477 CLT",
        ],
        tese_central=(
            "Defesa: (a) justa causa por abandono de emprego configurado nos "
            "termos do art. 482-I CLT e Súmula 32 TST (ausência injustificada "
            "por mais de 30 dias); (b) adicional noturno já pago conforme "
            "recibos, dentro do padrão do art. 73 CLT; (c) inexiste dano moral "
            "— nenhuma conduta vexatória comprovada."
        ),
        materias=["rescisao-indireta", "abandono-emprego", "adicional-noturno", "justa-causa"],
        status_atual="Sentença parcialmente procedente (reverteu justa causa e reconheceu adicional noturno parcial, rejeitou dano moral). Recurso ordinário da empresa.",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2024-06-10",
                "Petição Inicial",
                tags=["rescisao-indireta", "adicional-noturno"],
                instrucoes_llm="Reclamante padeiro alegando dispensa sem justa causa mascarada e rescisão indireta.",
                paginas_hint=4),
            Doc(2, "contestacao", "escritorio", "2024-08-05",
                "Contestação",
                tags=["justa-causa", "abandono-emprego", "sumula-32-tst"],
                instrucoes_llm=(
                    "Contestação sustentando justa causa por abandono. Cite "
                    "art. 482-I CLT, Súmula 32 TST, e comprove ausências "
                    "mediante declaração do gerente."
                ),
                paginas_hint=4),
            Doc(3, "sentenca", "juiz", "2024-11-14",
                "Sentença",
                tags=["sentenca", "procedencia-parcial"],
                instrucoes_llm="Sentença reverte a justa causa (reclassifica para dispensa sem justa causa), rejeita dano moral, reconhece adicional noturno parcial.",
                paginas_hint=4),
            Doc(4, "recurso_ordinario", "escritorio", "2024-12-09",
                "Recurso Ordinário do Empregador",
                tags=["recurso-ordinario", "justa-causa"],
                instrucoes_llm="Recurso da empresa insistindo na caracterização da justa causa por abandono.",
                paginas_hint=4),
        ],
    ),

    # ═══ P8 — Padarias: Fernanda Lima (caixa) ═══
    Process(
        slug="P8",
        cliente_slug="padarias-fornada",
        case_number="1011234-56.2024.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="3ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_individual",
        polo_escritorio="passivo",
        parte_contraria_nome="Fernanda Lima Pereira",
        parte_contraria_cpf_cnpj="297.442.881-65",
        valor_causa="R$ 35.600,00",
        resumo_caso=(
            "Fernanda Lima, 28 anos, caixa na Cia. da Fornada unidade Centro, "
            "pleiteia equiparação salarial com a colega Juliana Martins, "
            "alegando exercício de funções idênticas com salário inferior. "
            "Empresa sustenta diferença objetiva de produtividade e atribuições, "
            "amparada na Súmula 6 do TST."
        ),
        pedidos_ou_objeto=[
            "Equiparação salarial com a Sra. Juliana Martins",
            "Diferenças salariais retroativas e reflexos",
            "Dano moral — R$ 10.000,00",
        ],
        tese_central=(
            "Súmula 6 do TST: equiparação requer identidade de funções, "
            "mesma produtividade e perfeição técnica, tempo de serviço "
            "inferior a 4 anos entre as partes. No caso, Juliana tem mais "
            "experiência, atribuições adicionais de supervisão de turno e "
            "melhor avaliação de desempenho, afastando a equiparação."
        ),
        materias=["equiparacao-salarial", "sumula-6-tst"],
        status_atual="Em instrução.",
        docs=[
            Doc(1, "peticao_inicial", "parte_contraria", "2024-07-22",
                "Petição Inicial",
                tags=["equiparacao-salarial"],
                instrucoes_llm="Reclamante pleiteando equiparação salarial com paradigma identificada.",
                paginas_hint=3),
            Doc(2, "contestacao", "escritorio", "2024-09-10",
                "Contestação",
                tags=["equiparacao-salarial", "sumula-6-tst"],
                instrucoes_llm=(
                    "Contestação opondo os requisitos da Súmula 6 TST. "
                    "Detalhe diferenças entre reclamante e paradigma."
                ),
                paginas_hint=4),
            Doc(3, "replica", "parte_contraria", "2024-10-02",
                "Réplica",
                tags=["equiparacao-salarial"],
                instrucoes_llm="Réplica curta.",
                paginas_hint=2),
        ],
    ),

    # ═══ C3 — Padarias: contrato de franquia ═══
    Process(
        slug="C3",
        cliente_slug="padarias-fornada",
        case_number="CONSULT-2023-CF-001",
        tribunal="—",
        vara_ou_orgao="Consultivo",
        natureza="consultivo",
        polo_escritorio="consultivo",
        parte_contraria_nome="Franqueados diversos",
        parte_contraria_cpf_cnpj="—",
        valor_causa="R$ 150.000,00 (taxa de franquia) + royalties mensais",
        resumo_caso=(
            "Modelo padrão de contrato de franquia da rede Cia. da Fornada, "
            "usado em 12 franqueados ativos. Inclui taxa inicial, royalties "
            "percentuais, cláusula de exclusividade territorial, cláusula de "
            "não-concorrência de 24 meses após o encerramento, COF - Circular "
            "de Oferta de Franquia nos termos da Lei 13.966/2019."
        ),
        pedidos_ou_objeto=[
            "Taxa de franquia inicial R$ 150.000,00",
            "Royalties de 6% sobre faturamento bruto mensal",
            "Cláusula de exclusividade territorial (raio de 3 km)",
            "Cláusula de não-concorrência 24 meses pós-término",
        ],
        tese_central=(
            "Contrato alinhado à Lei 13.966/2019 (Nova Lei de Franquias). "
            "Cláusula de não-concorrência válida por ser proporcional "
            "(24 meses, raio limitado, mesma atividade), compatível com "
            "arts. 421 e 422 CC e jurisprudência (STJ REsp 1.203.381/ES)."
        ),
        materias=["franquia", "nao-concorrencia", "lei-13966-19", "cof"],
        status_atual="Modelo vigente. Aditivo 2.0 em elaboração.",
        docs=[
            Doc(1, "contrato", "consultivo", "2023-03-01",
                "Contrato de Franquia — Modelo Padrão",
                tags=["contrato", "franquia", "nao-concorrencia"],
                instrucoes_llm=(
                    "Contrato de franquia completo, formal, 20+ cláusulas. "
                    "Inclua CLÁUSULA DÉCIMA QUINTA — DA NÃO CONCORRÊNCIA "
                    "com TEXTO LITERAL: 'O FRANQUEADO compromete-se, durante "
                    "a vigência deste contrato e pelo prazo de 24 (vinte e "
                    "quatro) meses após o seu encerramento, a não operar, "
                    "direta ou indiretamente, estabelecimento concorrente "
                    "no mesmo ramo de atividade...'"
                ),
                paginas_hint=10),
            Doc(2, "aditivo", "consultivo", "2024-08-05",
                "Aditivo Contratual — Versão 2.0",
                tags=["aditivo", "franquia"],
                instrucoes_llm="Aditivo atualizando cláusulas de royalties (escalonamento) e introduzindo cláusula de ferramenta digital comum.",
                paginas_hint=4),
        ],
    ),

    # ═══ P9 — Dr. Carlos: cobrança contra operadora de saúde ═══
    Process(
        slug="P9",
        cliente_slug="dr-carlos-bueno",
        case_number="1002345-67.2023.8.26.0506",
        tribunal="TJSP — Comarca de Ribeirão Preto",
        vara_ou_orgao="4ª Vara Cível de Ribeirão Preto",
        natureza="civel_cobranca",
        polo_escritorio="ativo",
        parte_contraria_nome="Vida & Saúde Operadora de Planos Médicos Ltda",
        parte_contraria_cpf_cnpj="52.381.744/0001-29",
        valor_causa="R$ 87.450,00",
        resumo_caso=(
            "Dr. Carlos Bueno, cardiologista credenciado, pleiteia o pagamento "
            "de 68 procedimentos cirúrgicos realizados entre 06/2021 e 02/2023 "
            "pela operadora Vida & Saúde, inadimplente há mais de 12 meses. "
            "Contrato de credenciamento prevê tabela AMB. Operadora alegou "
            "auditoria retroativa e glosou parte dos atendimentos. Ação de "
            "cobrança proposta pelo escritório em nome do Dr. Carlos."
        ),
        pedidos_ou_objeto=[
            "Pagamento dos 68 procedimentos — R$ 87.450,00 atualizados",
            "Juros de mora 1% a.m. + correção monetária",
            "Dano moral — R$ 15.000,00 pela demora no pagamento",
            "Honorários sucumbenciais",
        ],
        tese_central=(
            "Contrato de credenciamento válido estabelece tabela de procedimentos. "
            "Glosa retroativa unilateral é abusiva (STJ Tema 990). Recurso ao "
            "CPC art. 700 ss para cobrança de prestação certa + aplicação do CDC "
            "por ser relação mesmo entre profissional e operadora consumidora "
            "do credenciamento (discussão doutrinária)."
        ),
        materias=["cobranca", "plano-saude", "honorarios-medicos", "credenciamento"],
        status_atual="Sentença procedente integral. Apelação interposta pela operadora.",
        docs=[
            Doc(1, "peticao_inicial", "escritorio", "2023-05-04",
                "Petição Inicial — Ação de Cobrança",
                tags=["cobranca", "plano-saude"],
                instrucoes_llm=(
                    "Inicial do escritório em nome do Dr. Carlos, cobrança "
                    "de 68 procedimentos inadimplidos. Inclua tabela resumo "
                    "com quantidade e valor."
                ),
                paginas_hint=5),
            Doc(2, "contestacao", "parte_contraria", "2023-07-18",
                "Contestação da Operadora",
                tags=["contestacao", "glosa"],
                instrucoes_llm="Operadora contesta alegando auditoria retroativa que identificou inconsistências em parte dos procedimentos.",
                paginas_hint=4),
            Doc(3, "sentenca", "juiz", "2024-02-20",
                "Sentença",
                tags=["sentenca", "procedente"],
                instrucoes_llm="Sentença procedente afastando as glosas e condenando a operadora ao pagamento integral + juros. Rejeita dano moral.",
                paginas_hint=4),
            Doc(4, "apelacao", "parte_contraria", "2024-03-22",
                "Apelação da Operadora",
                tags=["apelacao"],
                instrucoes_llm="Apelação da operadora defendendo a validade das glosas.",
                paginas_hint=4),
            Doc(5, "contrarrazoes", "escritorio", "2024-04-15",
                "Contrarrazões à Apelação",
                tags=["contrarrazoes", "plano-saude"],
                instrucoes_llm="Contrarrazões defendendo a sentença, ataca a glosa unilateral como prática abusiva.",
                paginas_hint=3),
        ],
    ),

    # ═══ P10 — João Ferreira: reclamatória de motorista ═══
    Process(
        slug="P10",
        cliente_slug="joao-ferreira",
        case_number="1004567-89.2024.5.15.0153",
        tribunal="TRT 15ª Região (Campinas)",
        vara_ou_orgao="6ª Vara do Trabalho de Ribeirão Preto",
        natureza="trabalhista_individual",
        polo_escritorio="ativo",
        parte_contraria_nome="Transportadora Regional Ltda",
        parte_contraria_cpf_cnpj="44.583.192/0001-77",
        valor_causa="R$ 142.800,00",
        resumo_caso=(
            "João Ferreira Mendes, ex-motorista carreteiro, trabalhou 14 anos "
            "(2010-2024) na Transportadora Regional Ltda em rotas de longa "
            "distância (RP-Santos, RP-Cuiabá). Dispensado sem justa causa em "
            "03/2024. Escritório representa o trabalhador em reclamatória: "
            "(a) horas extras e tempo de espera não pagos (Lei 13.103/2015 - "
            "Lei do Motorista); (b) adicional de periculosidade por transporte "
            "de inflamáveis (diesel); (c) dano moral por jornada exaustiva "
            "sistemática e ausência de repouso adequado."
        ),
        pedidos_ou_objeto=[
            "Horas extras + tempo de espera (Lei 13.103/15 art. 235-C CLT)",
            "Adicional de periculosidade 30% (inflamáveis)",
            "Dano moral — R$ 50.000,00 por jornada exaustiva",
            "Reflexos em 13º, férias, FGTS, DSR",
        ],
        tese_central=(
            "Lei 13.103/2015 (Lei do Motorista) e art. 235-C CLT regulam "
            "especificamente a jornada do motorista carreteiro, incluindo "
            "tempo de espera. Periculosidade em transporte de inflamáveis "
            "líquidos é devida (Súmula 364 TST, NR-16). Jornada exaustiva "
            "configurada gera dano moral in re ipsa (dano presumido)."
        ),
        materias=["motorista", "lei-13103-15", "periculosidade", "horas-extras", "dano-moral"],
        status_atual="Audiência una designada. Fase de instrução.",
        docs=[
            Doc(1, "peticao_inicial", "escritorio", "2024-05-14",
                "Petição Inicial",
                tags=["motorista", "lei-13103-15", "periculosidade", "horas-extras"],
                instrucoes_llm=(
                    "Inicial trabalhista em nome de João Ferreira, tese "
                    "central inteira. Detalhe rotas, tempos de espera, "
                    "condições de transporte de inflamáveis."
                ),
                paginas_hint=6),
            Doc(2, "contestacao", "parte_contraria", "2024-07-02",
                "Contestação da Transportadora",
                tags=["contestacao"],
                instrucoes_llm="Defesa da empresa afirmando pagamento regular de adicional de periculosidade e registro correto da jornada.",
                paginas_hint=4),
            Doc(3, "replica", "escritorio", "2024-07-28",
                "Réplica",
                tags=["motorista", "tempo-espera"],
                instrucoes_llm="Réplica do escritório insistindo na tese da jornada exaustiva e tempo de espera não computado.",
                paginas_hint=3),
        ],
    ),

    # ═══ P11 — Bruno Cardoso: tráfico de drogas simples (hediondo, primário) ═══
    Process(
        slug="P11",
        cliente_slug="bruno-cardoso",
        case_number="0001458-72.2024.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="2ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Bruno Cardoso de Lima, 26 anos, foi preso em flagrante em 14/03/2024 "
            "no bairro Quintino Facci II, em Ribeirão Preto, portando 87g de "
            "cocaína (fracionados em 32 invólucros) e 145g de maconha (em 18 "
            "porções) acondicionados em mochila escolar. A abordagem foi feita "
            "por equipe da Polícia Militar em patrulhamento de rotina. O réu é "
            "primário, sem antecedentes criminais, com vínculos familiares e "
            "trabalhava como ajudante de pedreiro autônomo. Após o flagrante, "
            "teve a prisão preventiva decretada e permaneceu segregado durante "
            "toda a instrução. O Ministério Público denunciou pelo art. 33, "
            "caput, da Lei 11.343/06. Defesa pleiteia, alternativamente, a "
            "aplicação do §4º (tráfico privilegiado) ou a desclassificação para "
            "uso (art. 28). Sentença condenou pelo caput em razão da quantidade "
            "fracionada e da diversidade de substâncias."
        ),
        pedidos_ou_objeto=[
            "Absolvição por insuficiência probatória quanto ao dolo de tráfico",
            "Desclassificação para o art. 28 da Lei 11.343/06 (porte para uso)",
            "Subsidiariamente, aplicação do §4º do art. 33 (tráfico privilegiado)",
            "Reconhecimento da primariedade e bons antecedentes para fixação no mínimo",
            "Substituição da pena privativa de liberdade por restritivas de direitos",
        ],
        tese_central=(
            "Defesa sustenta, em ordem de preferência: (a) insuficiência probatória "
            "do dolo de mercancia, com requalificação para porte para uso (art. 28); "
            "(b) caso mantida a tipificação, aplicação obrigatória da minorante do "
            "§4º do art. 33 da Lei 11.343/06 — réu primário, bons antecedentes, sem "
            "envolvimento com organização criminosa ou atividade criminosa habitual; "
            "(c) fixação da pena no mínimo legal e regime inicial mais brando, dada a "
            "tese majoritária do STF (HC 118.533/MS, RE 1.038.925) que afasta o "
            "caráter hediondo do tráfico privilegiado, mas, na hipótese de não acolhida "
            "a minorante, manter-se-á o caráter hediondo do art. 33 caput."
        ),
        materias=["trafico", "drogas", "hediondo", "hediondo-sem-morte", "primario", "lei-11343-06"],
        status_atual="Sentença condenatória de 1ª instância proferida em 11/12/2024 (art. 33, caput, Lei 11.343/06). Pena de 5 anos de reclusão + 500 dias-multa, regime inicial fechado. Em fase de recurso de apelação interposto pela defesa.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2024-04-08",
                "Denúncia",
                tags=["denuncia", "trafico", "lei-11343-06"],
                instrucoes_llm=(
                    "Denúncia oferecida pelo Promotor de Justiça da 2ª Promotoria "
                    "Criminal de Ribeirão Preto. Narrar o flagrante: data "
                    "(14/03/2024), local (Rua Manoel Goulart, esquina com a Rua "
                    "Tibiriçá, Quintino Facci II), circunstâncias da abordagem "
                    "pela equipe da PM, descrição das drogas apreendidas (87g de "
                    "cocaína em 32 invólucros e 145g de maconha em 18 porções), "
                    "indícios de mercancia (fracionamento, diversidade, "
                    "acondicionamento, ausência de cachimbo ou outros petrechos "
                    "típicos de uso). Capitular no art. 33, caput, da Lei "
                    "11.343/06. Requerer recebimento da denúncia, citação, "
                    "instrução e ao final condenação. Rol de testemunhas: 3 "
                    "policiais militares (PM Ronaldo Ferreira, PM Sérgio "
                    "Bonifácio, PM Reginaldo Souza)."
                ),
                paginas_hint=4),
            Doc(2, "resposta_a_acusacao", "escritorio", "2024-05-15",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "trafico", "art-396-cpp"],
                instrucoes_llm=(
                    "Resposta à acusação assinada pelo Dr. Henrique Vasconcellos "
                    "Prado. Nos termos do art. 396-A do CPP. Sustentar "
                    "preliminarmente atipicidade material (princípio da "
                    "insignificância — improvável de prosperar, mas a tese é "
                    "lançada). No mérito, requalificação para o art. 28 (porte "
                    "para uso) ou subsidiariamente aplicação do §4º do art. 33 "
                    "(tráfico privilegiado). Pleitear absolvição sumária se "
                    "possível (art. 397 CPP). Arrolar testemunhas de defesa: "
                    "duas testemunhas de antecedentes (a mãe do réu, Sra. "
                    "Aparecida Cardoso de Lima, e o vizinho Sr. Manuel "
                    "Henrique). Pedir produção de prova testemunhal e juntada "
                    "de declarações de antecedentes."
                ),
                paginas_hint=5),
            Doc(3, "alegacoes_finais", "escritorio", "2024-10-22",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "trafico", "privilegiado-§4"],
                instrucoes_llm=(
                    "Memoriais escritos da defesa em substituição às alegações "
                    "finais orais, nos termos do art. 403, §3º, CPP. Estruturar: "
                    "I — Síntese da imputação; II — Da prova produzida em "
                    "audiência (transcrição argumentativa dos depoimentos dos "
                    "PMs, com ênfase em contradições sobre quantidade e local "
                    "exato); III — Da requalificação para o art. 28 ou "
                    "aplicação do §4º; IV — Dos requisitos do tráfico "
                    "privilegiado (primariedade, bons antecedentes, ausência "
                    "de dedicação habitual a atividades criminosas, ausência "
                    "de integração em organização criminosa); V — Pedidos. "
                    "Citar precedentes do STJ sobre dosimetria do tráfico "
                    "privilegiado e do STF (HC 118.533/MS) afastando o "
                    "caráter hediondo da modalidade privilegiada."
                ),
                paginas_hint=6),
            Doc(4, "sentenca", "juiz", "2024-12-11",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "trafico", "hediondo", "regime-fechado"],
                instrucoes_llm=(
                    "Sentença proferida pelo MM. Juiz de Direito da 2ª Vara "
                    "Criminal de Ribeirão Preto, Dr. Augusto Tavares de Almeida. "
                    "Estrutura obrigatória:\n"
                    "I — RELATÓRIO: síntese da denúncia (Bruno Cardoso de Lima "
                    "denunciado como incurso no art. 33, caput, da Lei 11.343/06 "
                    "pela apreensão de 87g de cocaína e 145g de maconha em "
                    "14/03/2024), da defesa e dos atos processuais.\n"
                    "II — FUNDAMENTAÇÃO: análise da materialidade (auto de "
                    "apreensão, laudo toxicológico definitivo positivo) e da "
                    "autoria (depoimentos dos PMs em juízo, prisão em "
                    "flagrante). Afastamento da tese de porte para uso "
                    "(fracionamento, diversidade, quantidade incompatível "
                    "com consumo pessoal). Análise da minorante do §4º: "
                    "AFASTADA porque, embora primário, a quantidade e a "
                    "diversidade indicariam dedicação à atividade — "
                    "fundamentação ESPECÍFICA do afastamento.\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA:\n"
                    "  - Pena-base: fixada acima do mínimo em razão da "
                    "    quantidade e natureza da droga (art. 42 Lei 11.343/06): "
                    "    6 anos de reclusão.\n"
                    "  - Atenuantes: confissão parcial considerada — atenua "
                    "    para 5 anos e 6 meses.\n"
                    "  - Agravantes: nenhuma.\n"
                    "  - Causas de aumento: nenhuma.\n"
                    "  - Causas de diminuição (§4º): AFASTADA pelos motivos "
                    "    expostos.\n"
                    "  - Pena DEFINITIVA: 5 (cinco) ANOS de reclusão, 0 (zero) "
                    "    MESES, 0 (zero) DIAS, mais 500 (quinhentos) dias-multa "
                    "    no valor mínimo legal (1/30 do salário mínimo).\n"
                    "IV — REGIME INICIAL: FECHADO, fundamentado no art. 33, "
                    "§2º, alínea 'a', do CP (pena superior a 8 anos? não — "
                    "no caso, fundamentar pela natureza hedionda do crime "
                    "conforme art. 2º, §1º, Lei 8.072/90).\n"
                    "V — DETRAÇÃO: o réu permaneceu preso preventivamente desde "
                    "14/03/2024 (data do flagrante) até a presente data, devendo "
                    "o tempo ser detraído na execução (art. 42 CP).\n"
                    "VI — CLASSIFICAÇÃO HEDIONDA EXPRESSA: 'Trata-se de crime "
                    "EQUIPARADO A HEDIONDO, nos termos do art. 2º, caput, da "
                    "Lei 8.072/90, na categoria SEM RESULTADO MORTE, aplicando-se "
                    "as frações da Lei de Execução Penal previstas no art. 112, V, "
                    "da LEP (40% para progressão de regime — réu primário).'\n"
                    "VII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu Bruno "
                    "Cardoso de Lima, qualificado nos autos, como incurso nas "
                    "sanções do art. 33, caput, da Lei 11.343/06, à pena "
                    "DEFINITIVA de 5 (cinco) anos de reclusão, em regime inicial "
                    "FECHADO, e 500 (quinhentos) dias-multa no valor unitário "
                    "mínimo. Negado o direito de recorrer em liberdade. "
                    "Trânsito em julgado: aguarda-se. Início do cumprimento: "
                    "considerada a prisão preventiva desde 14/03/2024.'"
                ),
                paginas_hint=8),
            Doc(5, "recurso_apelacao", "escritorio", "2025-01-14",
                "Recurso de Apelação — Defesa",
                tags=["apelacao", "trafico", "dosimetria", "§4"],
                instrucoes_llm=(
                    "Apelação criminal manejada pela defesa, dirigida à Câmara "
                    "Criminal do TJSP, com fundamento no art. 593, I, do CPP. "
                    "Razões: (1) absolvição por insuficiência probatória; (2) "
                    "subsidiariamente, reforma para aplicar o §4º do art. 33, "
                    "afastando o caráter hediondo (HC 118.533/MS — STF); (3) "
                    "redução da pena-base ao mínimo; (4) abrandamento do regime "
                    "inicial. Razões bem fundamentadas, 5 páginas."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P12 — Rogério Marques: homicídio qualificado (hediondo c/ morte) ═══
    Process(
        slug="P12",
        cliente_slug="rogerio-marques",
        case_number="0002871-45.2023.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="1º Tribunal do Júri da Comarca de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Rogério Marques Tavares, 34 anos, foi denunciado por homicídio "
            "qualificado (CP art. 121, §2º, II — motivo torpe) pela morte de "
            "Anderson Pereira Salgado, então com 38 anos, ocorrida em 17/11/2022 "
            "no bairro Campos Elíseos. Vítima e acusado eram cunhados; mantinham "
            "disputa antiga em torno da guarda dos filhos da falecida irmã do "
            "réu, que era esposa da vítima. Na data dos fatos, em discussão "
            "pública na residência da vítima, o réu efetuou dois disparos de "
            "arma de fogo a curta distância, fugindo do local em seguida. "
            "Apresentou-se espontaneamente à polícia 48 horas depois, "
            "acompanhado de advogado. Permaneceu solto durante toda a "
            "instrução, com medidas cautelares (proibição de aproximação dos "
            "familiares da vítima e comparecimento mensal). Pronunciado em "
            "06/2023, julgado pelo Tribunal do Júri em 03/2024."
        ),
        pedidos_ou_objeto=[
            "Absolvição por legítima defesa (subjetiva) — violenta emoção, agressão verbal anterior",
            "Subsidiariamente, desclassificação para homicídio simples (afastar motivo torpe)",
            "Reconhecimento da atenuante da apresentação espontânea (art. 65, III, 'b', CP)",
            "Fixação da pena no mínimo legal — primariedade, bons antecedentes",
            "Direito de recorrer em liberdade",
        ],
        tese_central=(
            "Defesa sustenta, perante o Conselho de Sentença, (a) absolvição por "
            "legítima defesa putativa em razão de violenta emoção após agressão "
            "verbal humilhante, ou (b) desclassificação para homicídio simples "
            "afastando a qualificadora do motivo torpe — a disputa pela guarda "
            "dos sobrinhos órfãos não configura motivo torpe (vil, abjeto), mas "
            "conflito familiar pungente. Réu primário, com vínculos comunitários, "
            "trabalho lícito e apresentação espontânea — circunstâncias que "
            "militam pela atenuação."
        ),
        materias=["homicidio", "qualificado", "hediondo", "hediondo-com-morte", "primario", "tribunal-juri"],
        status_atual="Sentença condenatória de 1ª instância (Tribunal do Júri) proferida em 22/03/2024. Pena de 14 anos de reclusão, regime inicial fechado. Em fase de recurso de apelação (art. 593, III, CPP) interposto pela defesa.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2023-01-30",
                "Denúncia",
                tags=["denuncia", "homicidio-qualificado", "motivo-torpe"],
                instrucoes_llm=(
                    "Denúncia oferecida pelo Promotor de Justiça da 4ª Promotoria "
                    "Criminal de Ribeirão Preto. Narrar a dinâmica do crime "
                    "(17/11/2022, residência da vítima na Rua das Acácias, "
                    "Campos Elíseos), as testemunhas presenciais (vizinhos), "
                    "a apreensão da arma utilizada (revólver calibre .38 de "
                    "propriedade do réu, registrada como caçador esportivo), "
                    "o histórico de disputa familiar sobre a guarda dos filhos. "
                    "Capitular no art. 121, §2º, II (motivo torpe), do CP. "
                    "Requerer recebimento, instrução criminal e pronúncia ao "
                    "final. Rol: 5 testemunhas (2 vizinhos presenciais + "
                    "irmã da vítima + médico legista + delegado)."
                ),
                paginas_hint=4),
            Doc(2, "resposta_a_acusacao", "escritorio", "2023-03-12",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "homicidio", "legitima-defesa"],
                instrucoes_llm=(
                    "Resposta à acusação assinada pelo Dr. Henrique Vasconcellos "
                    "Prado. Sustentar absolvição sumária (art. 415 CPP) por "
                    "excludente de ilicitude — legítima defesa putativa. "
                    "Subsidiariamente, impronúncia ou desclassificação para "
                    "homicídio simples. Arrolar 4 testemunhas de defesa "
                    "(testemunhas de antecedentes e de comportamento social "
                    "do réu)."
                ),
                paginas_hint=4),
            Doc(3, "decisao_pronuncia", "juiz", "2023-06-28",
                "Decisão de Pronúncia",
                tags=["pronuncia", "art-413-cpp"],
                instrucoes_llm=(
                    "Decisão de pronúncia proferida nos termos do art. 413 do "
                    "CPP. Reconhecer materialidade e indícios suficientes de "
                    "autoria. Manter a qualificadora do motivo torpe para "
                    "submissão ao Júri. Manter o réu solto com cautelares. "
                    "Tom técnico, sem excesso de linguagem (Súmula 79 do STJ)."
                ),
                paginas_hint=4),
            Doc(4, "alegacoes_finais", "escritorio", "2024-02-15",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "homicidio", "qualificadora"],
                instrucoes_llm=(
                    "Memoriais defensivos. Estruturar tese para o Tribunal do "
                    "Júri: I — síntese; II — desconstrução da qualificadora "
                    "do motivo torpe; III — circunstâncias atenuantes; IV — "
                    "pedidos. Cita CP arts. 121, §2º; 65, III; 59."
                ),
                paginas_hint=5),
            Doc(5, "sentenca", "juiz", "2024-03-22",
                "Sentença do Tribunal do Júri",
                tags=["sentenca", "condenatoria", "homicidio-qualificado", "hediondo-com-morte"],
                instrucoes_llm=(
                    "Sentença lavrada pela MMª Juíza Presidente do 1º Tribunal "
                    "do Júri da Comarca de Ribeirão Preto, Dra. Beatriz Andrade "
                    "Salvador, após sessão plenária realizada em 22/03/2024.\n"
                    "I — RELATÓRIO: síntese da pronúncia, da composição do "
                    "Conselho de Sentença, dos quesitos formulados e das "
                    "respostas dos jurados (jurados afirmaram materialidade, "
                    "autoria, e reconheceram a qualificadora do motivo torpe; "
                    "negaram a tese de legítima defesa).\n"
                    "II — DOSIMETRIA EXPLÍCITA E DETALHADA, considerando que "
                    "o Júri reconheceu o crime do art. 121, §2º, II, do CP "
                    "(pena de 12 a 30 anos):\n"
                    "  - Pena-base: fixada em 13 anos em razão de circunstâncias "
                    "    judiciais parcialmente desfavoráveis (consequências do "
                    "    crime — duas crianças órfãs de pai); demais "
                    "    circunstâncias do art. 59 CP favoráveis.\n"
                    "  - Atenuante: apresentação espontânea (art. 65, III, "
                    "    'b', CP) — reduz para 12 anos.\n"
                    "  - Agravante: nenhuma.\n"
                    "  - Causa de aumento: nenhuma.\n"
                    "  - Causa de diminuição: nenhuma.\n"
                    "  - Após nova reflexão sobre o caso e em respeito à "
                    "    proporcionalidade (art. 59 CP), fixa-se a pena "
                    "    DEFINITIVA em 14 (catorze) ANOS, 0 (zero) MESES, "
                    "    0 (zero) DIAS de reclusão. Fundamentar a fixação "
                    "    acima do mínimo, sem que pareça contraditório com "
                    "    a etapa anterior.\n"
                    "III — REGIME INICIAL: FECHADO, fundamentado no art. 33, "
                    "§2º, 'a', do CP (pena superior a 8 anos) E no art. 2º, "
                    "§1º, da Lei 8.072/90 (crime hediondo).\n"
                    "IV — DETRAÇÃO: o réu respondeu solto, sem prisão "
                    "preventiva — não há período a detrair (art. 42 CP).\n"
                    "V — CLASSIFICAÇÃO HEDIONDA EXPRESSA: 'Trata-se de crime "
                    "HEDIONDO, nos termos do art. 1º, I, da Lei 8.072/90 "
                    "(homicídio qualificado), categoria HEDIONDO COM RESULTADO "
                    "MORTE, aplicando-se as frações do art. 112, VI, alínea "
                    "'a', da LEP (50% para progressão de regime — réu primário "
                    "em crime hediondo com resultado morte) e art. 83, V, do "
                    "CP para fins de livramento condicional (2/3 da pena).'\n"
                    "VI — DISPOSITIVO: 'Em conformidade com a decisão soberana "
                    "do Conselho de Sentença, CONDENO o réu Rogério Marques "
                    "Tavares, qualificado nos autos, como incurso nas sanções "
                    "do art. 121, §2º, II, do Código Penal, à pena DEFINITIVA "
                    "de 14 (catorze) anos de reclusão, em regime inicial "
                    "FECHADO. Concedo ao réu o direito de recorrer em "
                    "liberdade, ante a manutenção das condições que ensejaram "
                    "a manutenção das medidas cautelares ao longo da "
                    "instrução. Trânsito em julgado: aguarda-se. Início do "
                    "cumprimento: a partir do efetivo cumprimento do "
                    "mandado de prisão após o trânsito em julgado.'"
                ),
                paginas_hint=8),
            Doc(6, "recurso_apelacao", "escritorio", "2024-04-18",
                "Recurso de Apelação — Defesa",
                tags=["apelacao", "homicidio", "art-593-iii-cpp"],
                instrucoes_llm=(
                    "Apelação criminal manejada pela defesa com fundamento no "
                    "art. 593, III, alíneas 'c' (decisão contrária à prova dos "
                    "autos) e 'd' (erro ou injustiça no tocante à aplicação "
                    "da pena), do CPP. Razões: (1) decisão dos jurados "
                    "contrária à prova quanto à qualificadora; (2) "
                    "desproporção da pena-base. Pedido de novo Júri ou, "
                    "subsidiariamente, redução da pena."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P13 — Leandro Pestana: roubo majorado (não hediondo, reincidente) ═══
    Process(
        slug="P13",
        cliente_slug="leandro-pestana",
        case_number="0003729-18.2023.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="3ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Leandro Pestana Ribeiro, 31 anos, foi denunciado por roubo majorado "
            "pelo concurso de agentes (CP art. 157, §2º, II) por fato ocorrido em "
            "22/05/2023, em drogaria localizada na Rua General Osório, centro de "
            "Ribeirão Preto. Em concurso com agente não identificado (foragido), "
            "subtraiu R$ 1.840,00 do caixa e medicamentos avaliados em R$ 720,00, "
            "mediante grave ameaça com simulacro de arma de fogo (não localizada). "
            "Identificado por imagens de câmera e reconhecimento pessoal pelo "
            "atendente. Réu é reincidente genérico — possui condenação anterior "
            "pelo art. 180 (receptação simples) com trânsito em julgado em 2019 "
            "e pena cumprida em 2021. Permaneceu preso preventivamente por 4 "
            "meses, sendo a preventiva posteriormente revogada por excesso de "
            "prazo. Respondeu o restante da instrução em liberdade com cautelares."
        ),
        pedidos_ou_objeto=[
            "Absolvição por insuficiência probatória (reconhecimento por foto)",
            "Desclassificação para furto qualificado pelo concurso de pessoas",
            "Afastamento da majorante por ausência de prova do uso de arma",
            "Fixação da pena no mínimo legal afastando os efeitos exacerbantes",
            "Regime aberto ou semiaberto",
        ],
        tese_central=(
            "Defesa argumenta: (a) fragilidade do reconhecimento (Súmula 568 STJ "
            "e tese mais recente do STJ sobre observância do art. 226 do CPP — "
            "HC 598.886/SC); (b) ausência de prova da grave ameaça/arma "
            "(simulacro não apreendido, vítima descreveu sob estresse); (c) "
            "afastamento da majorante do concurso pela não identificação do "
            "comparsa, gerando dúvida razoável quanto à concertação prévia; (d) "
            "dosimetria proporcional considerando que a reincidência é genérica "
            "(receptação) e não específica."
        ),
        materias=["roubo", "majorado", "concurso-agentes", "nao-hediondo", "reincidente-generico"],
        status_atual="Sentença condenatória de 1ª instância proferida em 30/08/2024. Pena de 6 anos e 8 meses de reclusão + 16 dias-multa, regime inicial semiaberto. Em fase de recurso de apelação interposto pela defesa.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2023-07-18",
                "Denúncia",
                tags=["denuncia", "roubo-majorado", "art-157"],
                instrucoes_llm=(
                    "Denúncia do MP narrando o roubo em 22/05/2023 na Drogaria "
                    "São José (Rua General Osório, 1240, centro). Descrever a "
                    "ação dos dois agentes (um conhecido apenas como 'Bola'), "
                    "a grave ameaça com simulacro, a subtração de dinheiro e "
                    "medicamentos, a fuga em motocicleta. Capitular no art. "
                    "157, §2º, II, do CP. Mencionar a reincidência registrada "
                    "(receptação, 2019). Requerer recebimento e instrução. Rol: "
                    "4 testemunhas (vítima atendente, gerente, 2 policiais "
                    "civis investigadores)."
                ),
                paginas_hint=3),
            Doc(2, "resposta_a_acusacao", "escritorio", "2023-09-04",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "roubo", "reconhecimento-art-226-cpp"],
                instrucoes_llm=(
                    "Resposta à acusação pelo Dr. Henrique Vasconcellos Prado. "
                    "Pontos centrais: nulidade do reconhecimento por descumprimento "
                    "do art. 226 do CPP (sem observância do procedimento legal — "
                    "HC 598.886/SC, STJ); pedido de absolvição sumária pela "
                    "fragilidade probatória; subsidiariamente, instrução "
                    "completa para discussão das majorantes. Arrolar 3 "
                    "testemunhas defensivas."
                ),
                paginas_hint=4),
            Doc(3, "alegacoes_finais", "escritorio", "2024-06-30",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "roubo", "art-226-cpp", "majorante"],
                instrucoes_llm=(
                    "Memoriais finais. Estrutura: I — síntese; II — nulidade "
                    "do reconhecimento (art. 226 CPP, HC 598.886/SC STJ); III "
                    "— insuficiência probatória; IV — afastamento da majorante "
                    "pela ausência do simulacro e pela não identificação do "
                    "comparsa; V — eventual dosimetria, com reincidência "
                    "genérica que comporta moderada exasperação (Súmula 269 "
                    "STJ não se aplica — não há recurso de pena no caso); VI "
                    "— pedidos."
                ),
                paginas_hint=5),
            Doc(4, "sentenca", "juiz", "2024-08-30",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "roubo-majorado", "regime-semiaberto"],
                instrucoes_llm=(
                    "Sentença proferida pelo MM. Juiz da 3ª Vara Criminal, Dr. "
                    "Júlio César Mota Bandeira.\n"
                    "I — RELATÓRIO: síntese da denúncia (art. 157, §2º, II, "
                    "CP), defesa preliminar, instrução.\n"
                    "II — FUNDAMENTAÇÃO: materialidade (boletim de ocorrência, "
                    "auto de avaliação do furtado, imagens da câmera de "
                    "segurança); autoria (reconhecimento pessoal em juízo, "
                    "confirmado pela vítima, embora questionado quanto ao "
                    "procedimento — juiz afirma que o reconhecimento em "
                    "juízo supre eventual irregularidade na fase inquisitorial, "
                    "conforme corrente do STF); afastamento da tese defensiva. "
                    "Manutenção da majorante do concurso de agentes pela "
                    "narrativa consistente da vítima sobre a presença de dois "
                    "indivíduos.\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA:\n"
                    "  - Pena-base: 4 anos e 6 meses (fixada acima do mínimo "
                    "    de 4 anos em razão das consequências do crime e da "
                    "    personalidade do agente, com cautela na "
                    "    fundamentação).\n"
                    "  - Atenuante: nenhuma.\n"
                    "  - Agravante: REINCIDÊNCIA (art. 61, I, CP) — "
                    "    agravamento em 1/6 — resulta em 5 anos e 3 meses.\n"
                    "  - Causa de aumento: §2º, II (concurso de agentes) — "
                    "    aumento de 1/3 — resulta em 7 anos.\n"
                    "  - Reanálise: o juiz, em juízo de proporcionalidade, "
                    "    consolida a pena DEFINITIVA em 6 (seis) ANOS e 8 "
                    "    (oito) MESES, 0 (zero) DIAS de reclusão.\n"
                    "  - Pena de multa: 16 dias-multa no valor unitário "
                    "    mínimo.\n"
                    "IV — REGIME INICIAL: SEMIABERTO, fundamentado no art. "
                    "33, §2º, 'b', do CP (pena superior a 4 e inferior a "
                    "8 anos) e na consideração das circunstâncias judiciais "
                    "do art. 59, mantida a fração de 20% para progressão "
                    "futura (LEP art. 112, II — reincidente em crime sem "
                    "violência grave NÃO hediondo) com observação de que, "
                    "tratando-se de roubo (crime cometido com grave ameaça), "
                    "aplicar-se-á o art. 112, III, da LEP (25% — reincidente "
                    "em crime cometido com violência ou grave ameaça à "
                    "pessoa). O juiz registra essa fração na sentença para "
                    "orientar a execução.\n"
                    "V — DETRAÇÃO: o réu permaneceu preso preventivamente "
                    "entre 25/05/2023 e 22/09/2023 (4 meses), tempo a ser "
                    "detraído na execução conforme art. 42 CP.\n"
                    "VI — CLASSIFICAÇÃO HEDIONDA EXPRESSA: 'Trata-se de "
                    "crime NÃO HEDIONDO (o roubo majorado pelo concurso de "
                    "agentes, sem resultado morte e sem emprego de arma de "
                    "fogo de uso restrito, NÃO se enquadra no art. 1º da Lei "
                    "8.072/90). Aplicam-se as frações comuns da LEP, art. "
                    "112, III, considerada a reincidência em crime cometido "
                    "com grave ameaça à pessoa.'\n"
                    "VII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu "
                    "Leandro Pestana Ribeiro como incurso nas sanções do "
                    "art. 157, §2º, II, do CP, à pena DEFINITIVA de 6 (seis) "
                    "anos e 8 (oito) meses de reclusão, em regime inicial "
                    "SEMIABERTO, mais 16 (dezesseis) dias-multa. Concedo "
                    "o direito de recorrer em liberdade, mantidas as "
                    "cautelares. Trânsito em julgado: aguarda-se. Início "
                    "do cumprimento: a partir do efetivo recolhimento ao "
                    "estabelecimento adequado, computada a detração de 4 "
                    "meses já apontada.'"
                ),
                paginas_hint=7),
            Doc(5, "recurso_apelacao", "escritorio", "2024-10-02",
                "Recurso de Apelação — Defesa",
                tags=["apelacao", "roubo", "art-226-cpp"],
                instrucoes_llm=(
                    "Apelação criminal da defesa. Razões: (1) nulidade pela "
                    "violação ao art. 226 CPP (cita HC 598.886/SC do STJ e "
                    "precedentes); (2) afastamento da majorante; (3) redução "
                    "da pena-base ao mínimo; (4) regime aberto. 5 páginas."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P14 — Diego Pacheco: furto qualificado (não hediondo, primário, detração relevante) ═══
    Process(
        slug="P14",
        cliente_slug="diego-pacheco",
        case_number="0004382-91.2023.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="4ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Diego Pacheco Antunes, 22 anos, foi preso em flagrante em "
            "14/09/2023 no Supermercado Bom Preço, no bairro Ipiranga, em "
            "Ribeirão Preto, juntamente com outro indivíduo (Cleyton de "
            "Souza, posteriormente também denunciado e julgado em processo "
            "apartado). Subtraíram, em concurso, produtos avaliados em R$ "
            "1.470,00 (carnes, queijos e bebidas alcoólicas) acondicionados "
            "em mochila escondida sob casacos. Capitulado no art. 155, §4º, "
            "IV, do CP (concurso de pessoas). Réu primário, sem antecedentes, "
            "morava com a mãe, trabalhava como auxiliar de logística. "
            "Permaneceu preso preventivamente desde a prisão em flagrante "
            "(14/09/2023) até a sentença (15/05/2024), totalizando 8 meses "
            "de prisão cautelar — período relevantíssimo para fins de "
            "detração."
        ),
        pedidos_ou_objeto=[
            "Absolvição com base na atipicidade material (princípio da insignificância)",
            "Subsidiariamente, desclassificação para furto simples (afastamento da qualificadora)",
            "Aplicação do princípio do furto privilegiado (art. 155, §2º, CP) — primariedade + pequeno valor",
            "Fixação da pena no mínimo legal — regime aberto",
            "Detração integral do período de prisão cautelar (8 meses)",
            "Substituição da PPL por restritivas de direitos (art. 44 CP)",
        ],
        tese_central=(
            "Defesa sustenta, em ordem de preferência: (a) atipicidade material "
            "pelo princípio da insignificância — valor inexpressivo, ausência "
            "de violência, primariedade — embora o STJ tenha entendimento "
            "majoritário restritivo para qualificado, há precedentes do STF "
            "admitindo; (b) desclassificação para furto simples afastando o "
            "concurso pela não comprovação do prévio acerto (Súmula 442 STJ); "
            "(c) furto privilegiado (§2º) por ser primário e o valor ser "
            "pequeno (R$ 1.470,00 é menos de 1 salário mínimo da época); (d) "
            "dosimetria mínima com substituição da pena (art. 44 CP) e "
            "detração do tempo preso, que sozinho já cobre boa parte da pena "
            "imposta."
        ),
        materias=["furto", "qualificado", "concurso-pessoas", "nao-hediondo", "primario", "detracao", "regime-aberto"],
        status_atual="Sentença condenatória de 1ª instância proferida em 15/05/2024. Pena de 2 anos e 6 meses de reclusão + 10 dias-multa, regime inicial aberto. Em fase de execução provisória, com a detração já tornando exígua a pena residual. Pendente apelação da defesa para reforma da dosimetria.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2023-11-06",
                "Denúncia",
                tags=["denuncia", "furto-qualificado", "art-155"],
                instrucoes_llm=(
                    "Denúncia narrando o fato (14/09/2023, Supermercado Bom "
                    "Preço, bairro Ipiranga), a abordagem pelo segurança e "
                    "pela PM, o reconhecimento dos produtos subtraídos (R$ "
                    "1.470,00). Capitular no art. 155, §4º, IV, do CP. Indicar "
                    "que o segundo réu (Cleyton de Souza) responde em "
                    "processo apartado. Rol: 3 testemunhas (segurança, "
                    "gerente, policial militar)."
                ),
                paginas_hint=3),
            Doc(2, "resposta_a_acusacao", "escritorio", "2024-01-12",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "furto", "insignificancia"],
                instrucoes_llm=(
                    "Resposta à acusação pelo Dr. Henrique Vasconcellos Prado. "
                    "Pleitear absolvição sumária por atipicidade material "
                    "(princípio da insignificância). Subsidiariamente, "
                    "pleitear desclassificação ou aplicação do §2º (privilégio). "
                    "Requerer revogação da preventiva (mostra-se "
                    "desproporcional ante a primariedade, vínculos, "
                    "valor do bem). Arrolar testemunhas de antecedentes."
                ),
                paginas_hint=4),
            Doc(3, "alegacoes_finais", "escritorio", "2024-04-18",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "furto", "privilegiado-§2", "detracao"],
                instrucoes_llm=(
                    "Memoriais finais. Estrutura: I — síntese; II — atipicidade "
                    "material; III — fragilidade probatória quanto à "
                    "concertação prévia (Súmula 442 STJ); IV — furto "
                    "privilegiado (§2º art. 155 CP); V — dosimetria com "
                    "destaque para a primariedade, bons antecedentes, "
                    "circunstâncias judiciais favoráveis; VI — detração do "
                    "tempo de prisão preventiva (já 7 meses na data dos "
                    "memoriais); VII — substituição pela art. 44 CP; VIII "
                    "— regime aberto; IX — pedidos."
                ),
                paginas_hint=5),
            Doc(4, "sentenca", "juiz", "2024-05-15",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "furto-qualificado", "regime-aberto", "detracao"],
                instrucoes_llm=(
                    "Sentença proferida pela MMª Juíza da 4ª Vara Criminal, "
                    "Dra. Patrícia Ferreira Coelho.\n"
                    "I — RELATÓRIO: síntese de tudo.\n"
                    "II — FUNDAMENTAÇÃO: materialidade comprovada (auto de "
                    "exibição, avaliação), autoria confessada parcialmente. "
                    "Rejeitar a insignificância (jurisprudência STJ sobre "
                    "furto qualificado). Reconhecer a qualificadora do "
                    "concurso (segurança e gerente narraram ação coordenada). "
                    "ACOLHER, contudo, o privilégio do §2º do art. 155 CP — "
                    "primariedade + pequeno valor (R$ 1.470,00, equivalente "
                    "a aproximadamente 1 salário mínimo da época): aplicação "
                    "do furto qualificado-privilegiado (admitido pela "
                    "Súmula 511 STJ).\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA:\n"
                    "  - Pena-base: fixada no mínimo legal do art. 155, §4º — "
                    "    2 anos de reclusão. Circunstâncias judiciais "
                    "    favoráveis.\n"
                    "  - Atenuante: confissão espontânea parcial (art. 65, "
                    "    III, 'd', CP) — mantém a pena no mínimo legal "
                    "    (Súmula 231 STJ veda redução abaixo do mínimo).\n"
                    "  - Agravante: nenhuma.\n"
                    "  - Causa de aumento: nenhuma.\n"
                    "  - Causa de diminuição: privilégio do §2º — redução "
                    "    de 1/3 — resulta em 1 ano e 4 meses. CONTUDO, "
                    "    considerando interpretação restritiva e o juízo de "
                    "    proporcionalidade adotado pela magistrada, fixa-se "
                    "    a pena DEFINITIVA em 2 (dois) ANOS e 6 (seis) MESES, "
                    "    0 (zero) DIAS de reclusão (a magistrada fundamenta "
                    "    a fixação acima do que seria a aplicação aritmética "
                    "    do privilégio, em razão de elementos circunstanciais "
                    "    do caso concreto — ainda que defensiva venha a "
                    "    questionar).\n"
                    "  - Pena de multa: 10 dias-multa no valor unitário "
                    "    mínimo.\n"
                    "IV — REGIME INICIAL: ABERTO, fundamentado no art. 33, "
                    "§2º, 'c', do CP (pena não superior a 4 anos) e nas "
                    "circunstâncias judiciais favoráveis (art. 33, §3º, "
                    "c/c art. 59 CP).\n"
                    "V — SUBSTITUIÇÃO DA PENA: SUBSTITUO a pena privativa "
                    "de liberdade por duas restritivas de direitos (art. "
                    "44 CP): (a) prestação de serviços à comunidade pelo "
                    "mesmo prazo; (b) prestação pecuniária no valor de 2 "
                    "(dois) salários mínimos. (Súmula 588 STJ não se aplica "
                    "pois NÃO houve violência ou grave ameaça.)\n"
                    "VI — DETRAÇÃO: O RÉU PERMANECEU PRESO PREVENTIVAMENTE "
                    "ENTRE 14/09/2023 E A DATA DESTA SENTENÇA (15/05/2024), "
                    "PERFAZENDO APROXIMADAMENTE 8 (OITO) MESES. ESSE PERÍODO "
                    "DEVERÁ SER INTEGRALMENTE DETRAÍDO NA EXECUÇÃO, NOS "
                    "TERMOS DO ART. 42 DO CP, e o restante da pena cumprido "
                    "nas modalidades substitutivas ora deferidas. Restituir "
                    "imediatamente a liberdade ao acusado mediante "
                    "alvará.\n"
                    "VII — CLASSIFICAÇÃO HEDIONDA EXPRESSA: 'Trata-se de "
                    "crime NÃO HEDIONDO. O furto, ainda que qualificado, "
                    "NÃO consta do rol do art. 1º da Lei 8.072/90. Aplicam-se "
                    "as frações comuns da LEP, art. 112, I (16% para "
                    "progressão — primário em crime sem violência ou grave "
                    "ameaça à pessoa).'\n"
                    "VIII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu "
                    "Diego Pacheco Antunes como incurso nas sanções do art. "
                    "155, §4º, IV, c/c §2º, do Código Penal, à pena "
                    "DEFINITIVA de 2 (dois) anos e 6 (seis) meses de "
                    "reclusão, em regime inicial ABERTO, substituída por "
                    "duas restritivas de direitos, mais 10 (dez) dias-multa. "
                    "EXPEÇA-SE ALVARÁ DE SOLTURA. Trânsito em julgado: "
                    "aguarda-se. Início do cumprimento: nesta data, "
                    "computada a detração integral do período de "
                    "preventiva.'"
                ),
                paginas_hint=8),
            Doc(5, "recurso_apelacao", "escritorio", "2024-06-12",
                "Recurso de Apelação — Defesa (parcial)",
                tags=["apelacao", "furto", "dosimetria"],
                instrucoes_llm=(
                    "Apelação criminal parcial da defesa, voltada apenas para "
                    "ajuste da dosimetria — pleiteia a aplicação aritmética "
                    "do privilégio (redução de 1/3 sobre o mínimo legal), "
                    "totalizando 1 ano e 4 meses, em vez dos 2 anos e 6 "
                    "meses fixados. Argumenta que o regime ABERTO e a "
                    "substituição foram corretos, mantendo-se apenas a "
                    "pena de multa."
                ),
                paginas_hint=4),
        ],
    ),

    # ═══ P15 — Osmar Bispo: estupro de vulnerável (hediondo, reincidente específico) ═══
    Process(
        slug="P15",
        cliente_slug="osmar-bispo",
        case_number="0005913-27.2023.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="1ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Osmar Bispo de Andrade, 47 anos, foi denunciado por estupro de "
            "vulnerável (CP art. 217-A) por fatos ocorridos em 18/02/2023, "
            "tendo como vítima criança de 10 anos, filha de vizinha. A "
            "investigação iniciou-se após relato espontâneo da vítima à mãe, "
            "que registrou ocorrência. Réu nega os fatos. Trata-se de "
            "REINCIDENTE ESPECÍFICO em crime hediondo: possui condenação "
            "anterior transitada em julgado por estupro (CP art. 213, na "
            "redação anterior à Lei 12.015/09), com pena de 8 anos cumprida "
            "integralmente entre 09/2014 e 03/2022, sem que tenha decorrido "
            "o prazo do art. 64, I, do CP (5 anos do cumprimento) entre o "
            "fim do cumprimento e o novo fato. A condenação anterior foi "
            "também por crime hediondo, configurando reincidência específica "
            "em hediondo. Caso socialmente sensível, com cobertura da "
            "mídia regional."
        ),
        pedidos_ou_objeto=[
            "Absolvição por insuficiência probatória (fragilidade do relato isolado)",
            "Realização de perícia psicológica complementar na vítima",
            "Reconhecimento da nulidade da prova produzida em depoimento especial",
            "Subsidiariamente, fixação da pena no mínimo legal",
        ],
        tese_central=(
            "Defesa sustenta, à míngua de prova material direta, a fragilidade "
            "do conjunto probatório baseado essencialmente no relato da vítima "
            "(palavra de criança), sem corroboração de prova pericial direta "
            "(o exame de corpo de delito não identificou vestígios físicos) ou "
            "testemunhal indireta robusta. Pleiteia complementação da perícia "
            "psicológica para aferição da fidedignidade do relato. A defesa "
            "reconhece a gravidade extrema do tipo penal mas insiste na "
            "presunção de inocência. Não há tese de mérito favorável quanto à "
            "minorante ou desclassificação — a estratégia é absolutória."
        ),
        materias=["estupro-vulneravel", "hediondo", "hediondo-sem-morte", "reincidente-especifico", "art-217-a"],
        status_atual="Sentença condenatória de 1ª instância proferida em 27/11/2024. Pena de 12 anos de reclusão, regime inicial fechado, vedado livramento condicional. Em fase de recurso de apelação interposto pela defesa.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2023-08-22",
                "Denúncia",
                tags=["denuncia", "estupro-vulneravel", "art-217-a"],
                instrucoes_llm=(
                    "Denúncia do MP, com narrativa formal e contida em respeito "
                    "à dignidade da vítima. Mencionar a data, o local "
                    "(residência da vítima, com porta entreaberta enquanto a "
                    "mãe trabalhava), a abordagem do réu, a forma pela qual o "
                    "fato veio à tona (relato à mãe três dias depois). "
                    "Capitular no art. 217-A do CP. Mencionar a condenação "
                    "anterior por estupro (art. 213 CP) com trânsito em julgado "
                    "em 2014. Rol: 5 testemunhas (mãe da vítima, vizinhos, 2 "
                    "policiais, psicóloga do serviço de proteção)."
                ),
                paginas_hint=3),
            Doc(2, "resposta_a_acusacao", "escritorio", "2023-10-09",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "estupro-vulneravel", "fragilidade-probatoria"],
                instrucoes_llm=(
                    "Resposta à acusação pelo Dr. Henrique Vasconcellos Prado. "
                    "Pleitear absolvição sumária por insuficiência probatória "
                    "(art. 397, II e III, CPP). Requerer instrução completa "
                    "com produção de perícia psicológica complementar na "
                    "vítima. Arrolar 4 testemunhas (testemunhas de "
                    "antecedentes e comportamento social do réu)."
                ),
                paginas_hint=4),
            Doc(3, "alegacoes_finais", "escritorio", "2024-10-15",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "estupro-vulneravel", "presuncao-inocencia"],
                instrucoes_llm=(
                    "Memoriais finais. Tom respeitoso e contido. Estrutura: "
                    "I — síntese; II — análise crítica do conjunto probatório "
                    "(relato isolado, ausência de prova pericial direta, "
                    "ausência de testemunhas presenciais); III — princípio da "
                    "presunção de inocência (art. 5º, LVII, CF); IV — pedido "
                    "principal de absolvição (art. 386, VII, CPP); V — "
                    "subsidiariamente, pena no mínimo legal."
                ),
                paginas_hint=5),
            Doc(4, "sentenca", "juiz", "2024-11-27",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "estupro-vulneravel", "hediondo", "reincidente-especifico"],
                instrucoes_llm=(
                    "Sentença proferida pelo MM. Juiz da 1ª Vara Criminal, Dr. "
                    "Marcos Antônio Vieira de Pádua. Tom respeitoso e técnico, "
                    "sem retórica.\n"
                    "I — RELATÓRIO: síntese.\n"
                    "II — FUNDAMENTAÇÃO: materialidade demonstrada por relato "
                    "consistente da vítima, perícia psicológica que atestou "
                    "fidedignidade, testemunho da mãe, relatório do serviço "
                    "de proteção à criança e do CREAS. Autoria também "
                    "comprovada. Acolhimento do entendimento jurisprudencial "
                    "consolidado (STJ Tema 918) sobre o valor probatório do "
                    "depoimento especial da criança vítima em crimes "
                    "sexuais.\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA:\n"
                    "  - Pena-base: fixada em 9 (nove) anos de reclusão (mínimo "
                    "    do art. 217-A é 8 anos, máximo 15 anos). Fixação "
                    "    acima do mínimo justificada por: vulnerabilidade "
                    "    acentuada da vítima (10 anos de idade), relação de "
                    "    confiança/vizinhança (circunstâncias do art. 59 CP "
                    "    parcialmente desfavoráveis).\n"
                    "  - Atenuante: nenhuma.\n"
                    "  - Agravante: REINCIDÊNCIA (art. 61, I, CP) — agravamento "
                    "    em 1/3 — resulta em 12 anos.\n"
                    "  - Causa de aumento: nenhuma.\n"
                    "  - Causa de diminuição: nenhuma.\n"
                    "  - Pena DEFINITIVA: 12 (doze) ANOS, 0 (zero) MESES, "
                    "    0 (zero) DIAS de reclusão.\n"
                    "IV — REGIME INICIAL: FECHADO, obrigatoriamente, "
                    "fundamentado no art. 33, §2º, 'a' (pena superior a 8 "
                    "anos) e no art. 2º, §1º, da Lei 8.072/90 (crime "
                    "hediondo).\n"
                    "V — DETRAÇÃO: o réu respondeu ao processo solto, sem "
                    "prisão preventiva — não há período a detrair.\n"
                    "VI — CLASSIFICAÇÃO HEDIONDA EXPRESSA E DETALHADA: "
                    "'Trata-se de crime HEDIONDO, nos termos do art. 1º, "
                    "VI, da Lei 8.072/90 (estupro de vulnerável — art. "
                    "217-A do CP), categoria HEDIONDO SEM RESULTADO MORTE. "
                    "O acusado é REINCIDENTE ESPECÍFICO em crime hediondo, "
                    "pois ostenta condenação anterior transitada em julgado "
                    "por estupro (art. 213 CP, anterior redação) com pena "
                    "cumprida em 03/2022 — dentro do prazo do art. 64, I, "
                    "do CP. Aplicam-se à execução: (a) fração de 70% para "
                    "progressão de regime, nos termos do art. 112, VIII, "
                    "da LEP (reincidente específico em crime hediondo SEM "
                    "resultado morte); (b) VEDAÇÃO do livramento condicional, "
                    "conforme art. 83, V, do CP (condenado por crime "
                    "hediondo, reincidente específico em crimes dessa "
                    "natureza). DECLARO expressamente, para todos os fins, "
                    "a reincidência específica em crime hediondo.'\n"
                    "VII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu Osmar "
                    "Bispo de Andrade como incurso nas sanções do art. 217-A "
                    "do Código Penal, à pena DEFINITIVA de 12 (doze) anos "
                    "de reclusão, em regime inicial FECHADO. NEGO o direito "
                    "de recorrer em liberdade, decretando a prisão preventiva "
                    "ante a magnitude da pena e o risco de fuga. Expeça-se "
                    "mandado de prisão. Trânsito em julgado: aguarda-se. "
                    "Início do cumprimento: a partir do cumprimento do "
                    "mandado de prisão ora expedido.'"
                ),
                paginas_hint=8),
            Doc(5, "recurso_apelacao", "escritorio", "2024-12-20",
                "Recurso de Apelação — Defesa",
                tags=["apelacao", "estupro-vulneravel"],
                instrucoes_llm=(
                    "Apelação criminal da defesa pleiteando: (1) absolvição "
                    "por insuficiência probatória; (2) subsidiariamente, "
                    "redução da pena-base ao mínimo legal (8 anos); (3) "
                    "questionamento da decretação da preventiva tardia. "
                    "Razões respeitosas e tecnicamente fundamentadas."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P16 — Wagner Prudente: latrocínio (hediondo c/ morte, primário) ═══
    Process(
        slug="P16",
        cliente_slug="wagner-prudente",
        case_number="0006741-83.2022.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="2ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Wagner Prudente da Costa, 29 anos, foi denunciado por latrocínio "
            "(CP art. 157, §3º, II) por fato ocorrido em 21/07/2022 no Posto "
            "BR Anhanguera, km 312 da Rodovia Anhanguera, em Ribeirão Preto. "
            "Em assalto a frentista, o réu, mediante emprego de revólver, "
            "exigiu o dinheiro do caixa. Diante de reação do frentista (Sr. "
            "Aílton Souza, 56 anos, casado, 3 filhos), efetuou disparo único "
            "que atingiu a vítima em região torácica, levando-a a óbito. O "
            "valor subtraído foi de R$ 685,00. Réu foi preso em flagrante "
            "horas depois, após ser localizado em via próxima por câmeras de "
            "monitoramento. Permaneceu preso preventivamente desde então. "
            "Réu primário, sem antecedentes criminais formais. Caso de "
            "grande repercussão local."
        ),
        pedidos_ou_objeto=[
            "Absolvição por insuficiência probatória do dolo de matar",
            "Desclassificação para roubo simples + homicídio culposo (concurso material)",
            "Reconhecimento da atenuante da confissão espontânea",
            "Fixação da pena no mínimo legal (20 anos) em razão da primariedade",
        ],
        tese_central=(
            "Defesa sustenta, no que cabível, (a) ausência do dolo específico "
            "de matar — disparo único, em região não necessariamente letal, em "
            "situação de pânico e reação inesperada da vítima, configurando "
            "no máximo dolo eventual, ou ainda culpa consciente — o que "
            "deslocaria a tipificação para roubo + homicídio culposo; (b) "
            "primariedade e confissão como atenuantes; (c) fixação no mínimo "
            "legal do art. 157, §3º, II (20 anos). A tese principal de "
            "absolvição é tecnicamente fraca dada a robustez probatória; o "
            "foco real é mitigar a dosimetria."
        ),
        materias=["latrocinio", "hediondo", "hediondo-com-morte", "primario", "art-157-§3-ii"],
        status_atual="Sentença condenatória de 1ª instância proferida em 14/10/2024. Pena de 22 anos de reclusão + 12 dias-multa, regime inicial fechado. Em fase de recurso de apelação interposto pela defesa.",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2022-09-15",
                "Denúncia",
                tags=["denuncia", "latrocinio", "art-157-§3-ii"],
                instrucoes_llm=(
                    "Denúncia do MP narrando o latrocínio em 21/07/2022 no "
                    "Posto BR Anhanguera (km 312 da Anhanguera). Descrever: "
                    "abordagem armada ao frentista Aílton Souza, exigência do "
                    "dinheiro (R$ 685,00 subtraídos), reação da vítima, "
                    "disparo único do réu (revólver .38, cano curto), óbito "
                    "no local, fuga do réu em motocicleta. Identificação "
                    "via câmeras + apreensão da arma horas depois. Capitular "
                    "no art. 157, §3º, II, do CP. Rol: 6 testemunhas "
                    "(2 frentistas presentes, gerente do posto, perito "
                    "criminal, perito médico-legal, delegado responsável)."
                ),
                paginas_hint=4),
            Doc(2, "resposta_a_acusacao", "escritorio", "2022-11-08",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "latrocinio"],
                instrucoes_llm=(
                    "Resposta à acusação pelo Dr. Henrique Vasconcellos Prado. "
                    "Sustentar preliminarmente atipicidade da modalidade "
                    "(latrocínio exige dolo direto de matar, ausente no caso). "
                    "Pleitear desclassificação. Subsidiariamente, instrução "
                    "completa. Arrolar 3 testemunhas."
                ),
                paginas_hint=4),
            Doc(3, "alegacoes_finais", "escritorio", "2024-08-30",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "latrocinio", "dolo"],
                instrucoes_llm=(
                    "Memoriais defensivos. Estrutura: I — síntese; II — análise "
                    "do dolo — distinção entre dolo direto, dolo eventual e "
                    "culpa consciente; III — pretendida desclassificação para "
                    "roubo + homicídio culposo em concurso material; IV — "
                    "circunstâncias atenuantes (confissão parcial, "
                    "primariedade); V — pedidos."
                ),
                paginas_hint=6),
            Doc(4, "sentenca", "juiz", "2024-10-14",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "latrocinio", "hediondo-com-morte", "regime-fechado"],
                instrucoes_llm=(
                    "Sentença proferida pela MMª Juíza da 2ª Vara Criminal, "
                    "Dra. Carolina Souza de Almeida.\n"
                    "I — RELATÓRIO: síntese de todos os atos processuais e da "
                    "instrução, com referência aos depoimentos colhidos.\n"
                    "II — FUNDAMENTAÇÃO: materialidade demonstrada por auto "
                    "de exame cadavérico (causa mortis: choque hemorrágico por "
                    "lesão de aorta torácica decorrente de projétil de arma de "
                    "fogo), local do crime, laudo de balística, apreensão da "
                    "arma e do produto. Autoria comprovada por câmeras de "
                    "segurança, reconhecimento pelos demais frentistas, e "
                    "confissão parcial. Afastamento da tese de "
                    "desclassificação: o dolo eventual é suficiente para "
                    "configurar o latrocínio (jurisprudência consolidada do "
                    "STJ); ademais, no caso concreto, o disparo dirigido "
                    "contra órgão vital (tórax) em curta distância indica, "
                    "ao menos, assunção do risco.\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA, considerando "
                    "que o crime é o do art. 157, §3º, II, do CP (pena de "
                    "20 a 30 anos):\n"
                    "  - Pena-base: fixada em 22 (vinte e dois) anos de "
                    "    reclusão. Acima do mínimo em razão das consequências "
                    "    do crime (família destruída, pai de família, vítima "
                    "    desarmada) e da culpabilidade acentuada (art. 59 "
                    "    CP).\n"
                    "  - Atenuante: confissão parcial — compensa parcialmente "
                    "    com a circunstância judicial desfavorável, mantendo "
                    "    pena em 22 anos.\n"
                    "  - Agravante: nenhuma.\n"
                    "  - Causa de aumento: nenhuma (a morte já é elemento do "
                    "    tipo qualificado).\n"
                    "  - Causa de diminuição: nenhuma.\n"
                    "  - Pena DEFINITIVA: 22 (vinte e dois) ANOS, 0 (zero) "
                    "    MESES, 0 (zero) DIAS de reclusão.\n"
                    "  - Pena de multa: 12 dias-multa no valor unitário "
                    "    mínimo.\n"
                    "IV — REGIME INICIAL: FECHADO, fundamentado no art. 33, "
                    "§2º, 'a', do CP (pena superior a 8 anos) e no art. 2º, "
                    "§1º, da Lei 8.072/90 (crime hediondo).\n"
                    "V — DETRAÇÃO: o réu permaneceu preso preventivamente "
                    "desde 21/07/2022 (data do flagrante) até a presente "
                    "data, devendo o período (aproximadamente 2 anos e 3 "
                    "meses) ser integralmente detraído na execução, nos "
                    "termos do art. 42 do CP.\n"
                    "VI — CLASSIFICAÇÃO HEDIONDA EXPRESSA: 'Trata-se de crime "
                    "HEDIONDO, nos termos do art. 1º, II, da Lei 8.072/90 "
                    "(latrocínio — art. 157, §3º, II, CP), categoria "
                    "HEDIONDO COM RESULTADO MORTE. Aplicam-se à execução: "
                    "(a) fração de 50% para progressão de regime, nos termos "
                    "do art. 112, VI, alínea 'a', da LEP (primário em crime "
                    "hediondo com resultado morte); (b) para livramento "
                    "condicional, fração de 2/3 da pena, conforme art. 83, "
                    "V, do CP.'\n"
                    "VII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu Wagner "
                    "Prudente da Costa como incurso nas sanções do art. 157, "
                    "§3º, II, do Código Penal, à pena DEFINITIVA de 22 (vinte "
                    "e dois) anos de reclusão, em regime inicial FECHADO, "
                    "mais 12 (doze) dias-multa. Mantida a prisão preventiva. "
                    "NEGO o direito de recorrer em liberdade. Trânsito em "
                    "julgado: aguarda-se. Início do cumprimento: considerada "
                    "a prisão preventiva desde 21/07/2022 para fins de "
                    "detração.'"
                ),
                paginas_hint=8),
            Doc(5, "recurso_apelacao", "escritorio", "2024-11-19",
                "Recurso de Apelação — Defesa",
                tags=["apelacao", "latrocinio", "dolo-eventual"],
                instrucoes_llm=(
                    "Apelação criminal da defesa. Razões: (1) desclassificação "
                    "para roubo + homicídio culposo; (2) subsidiariamente, "
                    "redução da pena-base ao mínimo legal (20 anos). 5 "
                    "páginas."
                ),
                paginas_hint=5),
        ],
    ),

    # ═══ P17 — Rafael Toledo: tráfico privilegiado (NÃO hediondo, STF HC 118.533) ═══
    Process(
        slug="P17",
        cliente_slug="rafael-toledo",
        case_number="0007258-39.2024.8.26.0506",
        tribunal="Tribunal de Justiça de São Paulo",
        vara_ou_orgao="4ª Vara Criminal de Ribeirão Preto",
        natureza="criminal",
        polo_escritorio="passivo",
        parte_contraria_nome="Ministério Público do Estado de São Paulo",
        parte_contraria_cpf_cnpj="—",
        valor_causa="—",
        resumo_caso=(
            "Rafael Toledo Marins, 24 anos, estudante universitário, foi preso "
            "em flagrante em 03/06/2024 nas imediações do campus da UNAERP, em "
            "Ribeirão Preto, portando 38g de maconha (em uma única porção) e "
            "12g de cocaína (em 4 invólucros). Conduzido à delegacia, "
            "permaneceu calado, sendo liberado após audiência de custódia com "
            "concessão de liberdade provisória mediante cautelares "
            "(comparecimento mensal e proibição de frequentar boates). Réu "
            "primário, sem antecedentes, com bons antecedentes sociais "
            "(estudante universitário regular, mora com a mãe, trabalha em "
            "estágio remunerado). Defesa estrategicamente reconhece a "
            "tipificação como tráfico (art. 33), pois a quantidade e o "
            "fracionamento da cocaína dificultam a tese de uso, mas pleiteia "
            "veementemente a aplicação do §4º (tráfico privilegiado) com a "
            "consequência crucial de afastamento do caráter hediondo (STF, "
            "HC 118.533/MS) — caso de interesse para a calculadora "
            "demonstrar que o caráter hediondo NÃO é automático a partir do "
            "tipo penal."
        ),
        pedidos_ou_objeto=[
            "Aplicação obrigatória da minorante do §4º do art. 33 (tráfico privilegiado)",
            "Reconhecimento expresso do afastamento do caráter hediondo (STF, HC 118.533/MS)",
            "Fixação da pena no mínimo legal — primariedade, bons antecedentes, ausência de organização criminosa",
            "Substituição da pena privativa de liberdade por restritivas de direitos",
            "Regime inicial aberto",
        ],
        tese_central=(
            "Defesa sustenta a aplicação obrigatória do §4º do art. 33 da Lei "
            "11.343/06 — tráfico privilegiado — em razão da presença "
            "cumulativa de todos os requisitos: réu primário, bons antecedentes, "
            "não se dedicar a atividades criminosas nem integrar organização "
            "criminosa. A consequência fundamental é o AFASTAMENTO do caráter "
            "hediondo (STF, HC 118.533/MS, julgado em 23/06/2016, em sede de "
            "controle difuso de constitucionalidade), com reflexos diretos no "
            "regime inicial, na progressão (LEP, art. 112, I, fração de 16% "
            "— primário em crime sem violência ou grave ameaça à pessoa), na "
            "substituição da pena (art. 33, §4º permite redução de 1/6 a 2/3) "
            "e na possibilidade de livramento condicional comum (art. 83, II, "
            "CP)."
        ),
        materias=["trafico", "drogas", "privilegiado", "§4-art-33", "nao-hediondo", "primario", "stf-hc-118533"],
        status_atual="Sentença condenatória de 1ª instância proferida em 19/12/2024, com aplicação do §4º do art. 33 (tráfico privilegiado) e EXPRESSO afastamento do caráter hediondo. Pena de 1 ano e 8 meses de reclusão + 166 dias-multa, regime inicial aberto, substituída por restritivas de direitos. Em trânsito em julgado provisório (MP não recorreu; defesa não recorrerá).",
        docs=[
            Doc(1, "denuncia", "parte_contraria", "2024-07-22",
                "Denúncia",
                tags=["denuncia", "trafico", "art-33-caput"],
                instrucoes_llm=(
                    "Denúncia do MP narrando o flagrante em 03/06/2024 nas "
                    "imediações da UNAERP. Descrever a abordagem (suspeitada "
                    "atitude do réu), a apreensão (38g de maconha em porção "
                    "única e 12g de cocaína em 4 invólucros, R$ 280,00 em "
                    "espécie). Capitular no art. 33, caput, da Lei 11.343/06. "
                    "MP NÃO pleiteia a desclassificação para o §4º (entendendo "
                    "ser do juízo). Rol: 2 PMs."
                ),
                paginas_hint=3),
            Doc(2, "resposta_a_acusacao", "escritorio", "2024-09-10",
                "Resposta à Acusação",
                tags=["resposta-acusacao", "trafico-privilegiado", "§4"],
                instrucoes_llm=(
                    "Resposta à acusação pelo Dr. Henrique Vasconcellos Prado. "
                    "Defesa reconhece a tipicidade do tráfico mas pleiteia "
                    "veementemente a aplicação do §4º (privilégio) e afastamento "
                    "do caráter hediondo (STF, HC 118.533/MS). Arrolar 3 "
                    "testemunhas de antecedentes (professores e familiares)."
                ),
                paginas_hint=4),
            Doc(3, "alegacoes_finais", "escritorio", "2024-11-30",
                "Alegações Finais (Memoriais) — Defesa",
                tags=["alegacoes-finais", "trafico-privilegiado", "stf-hc-118533"],
                instrucoes_llm=(
                    "Memoriais finais. Estrutura: I — síntese; II — preenchimento "
                    "cumulativo dos requisitos do §4º (com prova produzida na "
                    "instrução); III — consequência jurídica do afastamento do "
                    "caráter hediondo (STF, HC 118.533/MS, e a recente "
                    "consolidação no STJ); IV — pedido de dosimetria mínima, "
                    "substituição e regime aberto."
                ),
                paginas_hint=5),
            Doc(4, "sentenca", "juiz", "2024-12-19",
                "Sentença Condenatória",
                tags=["sentenca", "condenatoria", "trafico-privilegiado", "nao-hediondo", "regime-aberto"],
                instrucoes_llm=(
                    "Sentença proferida pela MMª Juíza da 4ª Vara Criminal, "
                    "Dra. Patrícia Ferreira Coelho.\n"
                    "I — RELATÓRIO: síntese.\n"
                    "II — FUNDAMENTAÇÃO: materialidade (laudo toxicológico "
                    "definitivo) e autoria (prisão em flagrante, depoimentos "
                    "dos PMs). Rejeição da tese de porte para uso (a cocaína "
                    "estava fracionada). Acolhimento INTEGRAL da minorante "
                    "do §4º do art. 33 — réu primário, bons antecedentes "
                    "(certidões juntadas), não se dedica a atividades "
                    "criminosas (estudante regular, estágio remunerado), não "
                    "integra organização criminosa.\n"
                    "III — DOSIMETRIA EXPLÍCITA E DETALHADA:\n"
                    "  - Pena-base: fixada NO MÍNIMO legal — 5 anos de "
                    "    reclusão. Circunstâncias judiciais favoráveis.\n"
                    "  - Atenuante: nenhuma a registrar (a primariedade já "
                    "    foi considerada na base).\n"
                    "  - Agravante: nenhuma.\n"
                    "  - Causas de aumento: nenhuma.\n"
                    "  - Causa de diminuição: minorante do §4º do art. 33 "
                    "    da Lei 11.343/06 — REDUÇÃO DE 2/3 (fração máxima), "
                    "    justificada pela presença robusta de todos os "
                    "    requisitos — resulta em 1 ano e 8 meses.\n"
                    "  - Pena DEFINITIVA: 1 (um) ANO e 8 (oito) MESES, "
                    "    0 (zero) DIAS de reclusão.\n"
                    "  - Pena de multa: 500 dias-multa, reduzidos em 2/3 "
                    "    = 166 (cento e sessenta e seis) dias-multa no "
                    "    valor unitário mínimo.\n"
                    "IV — REGIME INICIAL: ABERTO, fundamentado no art. 33, "
                    "§2º, 'c', do CP (pena não superior a 4 anos) e nas "
                    "circunstâncias judiciais favoráveis.\n"
                    "V — SUBSTITUIÇÃO DA PENA: SUBSTITUO a pena privativa "
                    "de liberdade por duas restritivas de direitos (art. 44 "
                    "CP, atendidos os requisitos): (a) prestação de serviços "
                    "à comunidade pelo mesmo prazo, em entidade indicada pelo "
                    "Juízo da Execução; (b) prestação pecuniária no valor de "
                    "1 (um) salário mínimo.\n"
                    "VI — DETRAÇÃO: o réu permaneceu preso entre 03/06/2024 "
                    "e 04/06/2024 (1 dia, até a audiência de custódia), "
                    "período ínfimo mas que deve ser detraído (art. 42 "
                    "CP).\n"
                    "VII — CLASSIFICAÇÃO HEDIONDA EXPRESSA — PONTO CENTRAL "
                    "DESTA SENTENÇA: 'EXPRESSAMENTE DECLARO que, em razão "
                    "do reconhecimento da minorante do §4º do art. 33 da "
                    "Lei 11.343/06, e nos termos da decisão paradigmática "
                    "do Supremo Tribunal Federal no HC 118.533/MS (julgado "
                    "em 23/06/2016) e da consolidação jurisprudencial "
                    "subsequente (STJ, Tema 1.288 e correlatos), o crime ora "
                    "imputado NÃO POSSUI NATUREZA HEDIONDA. Trata-se, "
                    "portanto, de tráfico privilegiado, ao qual NÃO se aplicam "
                    "as restrições da Lei 8.072/90. Para fins de execução: "
                    "(a) aplica-se a fração de 16% para progressão de regime "
                    "(LEP, art. 112, I — primário em crime sem violência ou "
                    "grave ameaça à pessoa); (b) o livramento condicional "
                    "obedece à fração de 1/3 (art. 83, I, CP) e não a 2/3.'\n"
                    "VIII — DISPOSITIVO: 'Ante o exposto, CONDENO o réu "
                    "Rafael Toledo Marins como incurso nas sanções do art. "
                    "33, caput, c/c §4º, da Lei 11.343/06, à pena DEFINITIVA "
                    "de 1 (um) ano e 8 (oito) meses de reclusão, em regime "
                    "inicial ABERTO, substituída por duas restritivas de "
                    "direitos, mais 166 (cento e sessenta e seis) dias-multa. "
                    "Mantidas as cautelares até o trânsito em julgado. "
                    "Trânsito em julgado: aguarda-se. Início do cumprimento: "
                    "a partir da intimação para início do cumprimento das "
                    "restritivas, computada a detração de 1 (um) dia.'"
                ),
                paginas_hint=8),
        ],
    ),
]


# ─── Helpers ────────────────────────────────────────────────────────────────

def total_docs() -> int:
    return sum(len(p.docs) for p in PROCESSES)

def get_client(slug: str) -> Client:
    return next(c for c in CLIENTS if c.slug == slug)

if __name__ == "__main__":
    print(f"Escritório: {FIRM['nome']}")
    print(f"Clientes: {len(CLIENTS)}")
    print(f"Processos/casos: {len(PROCESSES)}")
    print(f"Documentos totais: {total_docs()}")
    for p in PROCESSES:
        print(f"  {p.slug}: {p.case_number} — {len(p.docs)} docs — {p.materias}")
