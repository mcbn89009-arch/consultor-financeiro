import csv
import io

import streamlit as st

st.set_page_config(page_title="Planejamento Financeiro", layout="wide")

st.markdown("""
<style>
    :root {
        --ink: #1D3029;
        --muted: #687871;
        --surface: #FFFFFF;
        --line: #E1E9E5;
        --accent: #1F6B52;
        --canvas: #F5F8F6;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2.25rem;
        padding-bottom: 3.5rem;
    }

    [data-testid="stAppViewContainer"] {
        background: var(--canvas);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    section[data-testid="stSidebar"] {
        background: #EDF3F0;
        border-right: 1px solid var(--line);
    }

    h1, h2, h3 {
        color: var(--ink);
        letter-spacing: -0.025em;
    }

    h1 {
        font-size: 2.15rem;
        font-weight: 650;
    }

    [data-testid="stCaptionContainer"] {
        color: var(--muted);
    }

    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: 1rem 1.1rem;
        box-shadow: 0 2px 8px rgba(29, 48, 41, 0.035);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
        font-size: 0.88rem;
    }

    [data-testid="stTabs"] [role="tablist"] {
        gap: 1rem;
        border-bottom: 1px solid var(--line);
    }

    [data-testid="stTabs"] button[role="tab"] {
        color: var(--muted);
        font-weight: 550;
    }

    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: var(--accent);
    }

    .stButton button, .stFormSubmitButton button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 2.7rem;
    }

    .stFormSubmitButton button {
        background: var(--accent);
        border-color: var(--accent);
    }

    [data-testid="stForm"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 1.4rem;
        box-shadow: 0 4px 18px rgba(29, 48, 41, 0.045);
    }

    [data-testid="stProgress"] > div > div {
        background: var(--accent);
    }

    hr {
        border-color: var(--line);
    }

    @media (max-width: 640px) {
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2rem;
        }

        h1 {
            font-size: 1.75rem;
        }
    }
</style>
""", unsafe_allow_html=True)


def formatar_reais(valor):
    valor_formatado = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {valor_formatado}"


def verificar_credenciais(usuario, senha):
    if "usuarios" in st.secrets:
        usuarios_validos = st.secrets["usuarios"]
    else:
        usuarios_validos = {
            "admin": "1234",
            "cliente01": "financas2026"
        }
    return usuario in usuarios_validos and usuarios_validos[usuario] == senha


def tela_login():
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.35, 1])
    with col2:
        st.caption("CONSULTORIA FINANCEIRA")
        st.title("Acesso à plataforma")
        st.markdown("Entre com as credenciais fornecidas pelo seu consultor.")
        with st.form("form_login"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar", use_container_width=True)

            if entrar:
                usuario = usuario.strip()
                if verificar_credenciais(usuario, senha):
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_logado"] = usuario
                    st.rerun()
                else:
                    st.error("Usuário ou senha incorretos.")


if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

if not st.session_state["autenticado"]:
    tela_login()
    st.stop()

valores_iniciais = {
    "cliente_legacy": "Cliente",
    "idade_legacy": 30,
    "dependentes_legacy": 0,
    "tipo_renda_legacy": "CLT / Servidor",
    "risco_legacy": "Conservador",
    "renda_legacy": 5000.0,
    "essenciais_legacy": 2500.0,
    "estilo_vida_legacy": 1200.0,
    "parcelas_dividas_legacy": 0.0,
    "reserva_atual_legacy": 10000.0,
    "divida_total_legacy": 0.0,
}
for chave, valor_inicial in valores_iniciais.items():
    st.session_state.setdefault(chave, valor_inicial)


def simular_juros_compostos(valor_inicial, aporte_mensal, taxa_anual, anos):
    taxa_mensal = (1 + taxa_anual) ** (1 / 12) - 1
    montante = valor_inicial
    for _ in range(anos * 12):
        montante = (montante + aporte_mensal) * (1 + taxa_mensal)
    return montante


with st.sidebar:
    st.caption("SESSÃO ATIVA")
    st.markdown(f"**{st.session_state['usuario_logado']}**")
    if st.button("Sair da conta", use_container_width=True):
        st.session_state["autenticado"] = False
        st.session_state["usuario_logado"] = ""
        st.rerun()
    st.markdown("---")
    st.caption("Planejamento financeiro")

st.caption("CONSULTORIA FINANCEIRA")
st.title("Planejamento financeiro")
st.markdown("Organize seu orçamento, acompanhe indicadores e defina os próximos passos.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Questionário", "Orçamento", "Diagnóstico", "Gerar planilha",
    "Perfil original (preservado)"
])

with tab1:
    st.subheader("Vamos conhecer sua situação financeira")
    st.caption("Responda às perguntas para preencher seu perfil e preparar seu planejamento.")
    with st.form("form_questionario"):
        st.markdown("#### Sobre você")
        nome_questionario = st.text_input(
            "Como podemos chamar você?",
            value=st.session_state.get("questionario_nome", "Cliente"),
            key="questionario_nome"
        )
        col1, col2 = st.columns(2)
        with col1:
            idade_questionario = st.number_input(
                "Qual é a sua idade?", min_value=18, max_value=100,
                value=st.session_state.get("questionario_idade", 30),
                key="questionario_idade"
            )
        with col2:
            dependentes_questionario = st.number_input(
                "Quantas pessoas dependem financeiramente de você?",
                min_value=0, max_value=15,
                value=st.session_state.get("questionario_dependentes", 0),
                key="questionario_dependentes"
            )
        tipo_renda_questionario = st.selectbox(
            "Como você recebe sua renda?",
            ["CLT / Servidor", "Autônomo / Empresário", "Aposentadoria / Renda passiva"],
            key="questionario_tipo_renda"
        )
        risco_questionario = st.selectbox(
            "Como você reagiria a uma queda temporária de 15% nos investimentos?",
            ["Conservador", "Moderado", "Arrojado"],
            help="Escolha a alternativa que melhor representa sua reação.",
            key="questionario_risco"
        )

        st.markdown("#### Sua situação mensal")
        col1, col2 = st.columns(2)
        with col1:
            renda_questionario = st.number_input(
                "Quanto você recebe líquido por mês? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_renda", 0.0),
                step=100.0, key="questionario_renda"
            )
            essenciais_questionario = st.number_input(
                "Quanto gasta com moradia, contas, mercado e saúde? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_essenciais", 0.0),
                step=100.0, key="questionario_essenciais"
            )
            estilo_vida_questionario = st.number_input(
                "Quanto gasta com lazer, compras e assinaturas? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_estilo_vida", 0.0),
                step=50.0, key="questionario_estilo_vida"
            )
        with col2:
            parcelas_dividas_questionario = st.number_input(
                "Quanto paga por mês em parcelas de dívidas? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_parcelas_dividas", 0.0),
                step=50.0, key="questionario_parcelas_dividas"
            )
            reserva_atual_questionario = st.number_input(
                "Quanto possui atualmente em investimentos e reservas? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_reserva_atual", 0.0),
                step=500.0, key="questionario_reserva_atual"
            )
            divida_total_questionario = st.number_input(
                "Qual é o saldo total das suas dívidas? (R$)",
                min_value=0.0, value=st.session_state.get("questionario_divida_total", 0.0),
                step=500.0, key="questionario_divida_total"
            )
        objetivo_questionario = st.text_input(
            "Qual é seu principal objetivo financeiro?",
            value=st.session_state.get("questionario_objetivo", ""),
            key="questionario_objetivo"
        )
        enviar_questionario = st.form_submit_button(
            "Salvar respostas", type="primary", use_container_width=True
        )

    if enviar_questionario:
        if not nome_questionario.strip():
            st.error("Informe como podemos chamar você para salvar as respostas.")
        else:
            st.session_state["cliente_legacy"] = nome_questionario.strip()
            st.session_state["idade_legacy"] = idade_questionario
            st.session_state["dependentes_legacy"] = dependentes_questionario
            st.session_state["tipo_renda_legacy"] = tipo_renda_questionario
            st.session_state["risco_legacy"] = risco_questionario
            st.session_state["renda_legacy"] = renda_questionario
            st.session_state["essenciais_legacy"] = essenciais_questionario
            st.session_state["estilo_vida_legacy"] = estilo_vida_questionario
            st.session_state["parcelas_dividas_legacy"] = parcelas_dividas_questionario
            st.session_state["reserva_atual_legacy"] = reserva_atual_questionario
            st.session_state["divida_total_legacy"] = divida_total_questionario
            st.session_state["questionario_respostas_salvas"] = True
            st.success("Respostas salvas. Elas já estão disponíveis no orçamento e no diagnóstico.")

    if st.session_state.get("questionario_respostas_salvas"):
        st.caption("Você pode atualizar suas respostas a qualquer momento e salvá-las novamente.")

with tab2:
    st.subheader("Orçamento mensal e patrimônio")
    st.caption("Revise os valores informados no questionário ou ajuste-os diretamente.")
    col1, col2 = st.columns(2)
    with col1:
        renda = st.number_input(
            "Renda líquida mensal (R$)", min_value=0.0,
            step=100.0, key="renda_legacy"
        )
        essenciais = st.number_input(
            "Despesas essenciais (R$)", min_value=0.0, step=100.0,
            help="Moradia, contas, mercado e saúde.", key="essenciais_legacy"
        )
        estilo_vida = st.number_input(
            "Estilo de vida (R$)", min_value=0.0, step=50.0,
            help="Lazer, delivery, compras e assinaturas.", key="estilo_vida_legacy"
        )
    with col2:
        parcelas_dividas = st.number_input(
            "Parcelas de dívidas (R$)", min_value=0.0, step=50.0,
            key="parcelas_dividas_legacy"
        )
        reserva_atual = st.number_input(
            "Patrimônio investido (R$)", min_value=0.0, step=500.0,
            key="reserva_atual_legacy"
        )
        divida_total = st.number_input(
            "Saldo total de dívidas (R$)", min_value=0.0, step=500.0,
            key="divida_total_legacy"
        )

with tab3:
    nome = st.session_state.get("cliente_legacy", "Cliente")
    idade = st.session_state.get("idade_legacy", 30)
    dependentes = st.session_state.get("dependentes_legacy", 0)
    tipo_renda = st.session_state.get("tipo_renda_legacy", "CLT / Servidor")
    risco = st.session_state.get("risco_legacy", "Conservador")
    if renda <= 0:
        st.warning("Informe uma renda mensal maior que zero na aba Orçamento.")
    else:
        despesa_total = essenciais + estilo_vida + parcelas_dividas
        saldo_livre = renda - despesa_total
        patrimonio_liquido = reserva_atual - divida_total

        pct_essenciais = (essenciais / renda) * 100
        pct_estilo = (estilo_vida / renda) * 100
        pct_dividas = (parcelas_dividas / renda) * 100
        taxa_poupanca = (saldo_livre / renda) * 100

        meses_reserva = 6 if ("CLT" in tipo_renda or "Aposentadoria" in tipo_renda) and dependentes == 0 else 12
        custo_base = essenciais + parcelas_dividas
        reserva_ideal = custo_base * meses_reserva
        cobertura_meses = (reserva_atual / custo_base) if custo_base > 0 else 0
        falta_reserva = max(0.0, reserva_ideal - reserva_atual)

        if saldo_livre < 0 or pct_dividas > 20 or divida_total > (renda * 3):
            perfil = "Endividado ou deficitário"
            cor_perfil = "error"
        elif reserva_atual < reserva_ideal:
            perfil = "Equilibrado em construção"
            cor_perfil = "warning"
        elif taxa_poupanca >= 20 and reserva_atual >= reserva_ideal:
            perfil = "Construtor de patrimônio"
            cor_perfil = "success"
        else:
            perfil = "Poupador conservador"
            cor_perfil = "info"

        st.subheader(f"Diagnóstico de {nome}")
        st.caption("Indicadores financeiros e recomendações para os próximos passos.")
        getattr(st, cor_perfil)(f"**Perfil:** {perfil}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Saldo mensal", formatar_reais(saldo_livre), f"{taxa_poupanca:.1f}% da renda")
        m2.metric("Patrimônio líquido", formatar_reais(patrimonio_liquido))
        m3.metric(f"Reserva ideal ({meses_reserva} meses)", formatar_reais(reserva_ideal))
        m4.metric("Cobertura da reserva", f"{cobertura_meses:.1f} meses")

        st.markdown("---")
        st.markdown("### Orçamento mensal")
        st.caption("Referência: regra 50 / 30 / 20.")
        st.write(f"**Essenciais:** {pct_essenciais:.1f}% (meta: até 50%)")
        st.progress(min(pct_essenciais / 100, 1.0))
        st.write(f"**Estilo de vida:** {pct_estilo:.1f}% (meta: até 30%)")
        st.progress(min(pct_estilo / 100, 1.0))
        st.write(f"**Dívidas:** {pct_dividas:.1f}% (meta: 0%)")
        st.progress(min(pct_dividas / 100, 1.0))

        st.markdown("---")
        st.markdown("### Plano de ação")
        if saldo_livre < 0:
            st.error(f"**Rever o orçamento:** déficit mensal de {formatar_reais(abs(saldo_livre))}. Avalie reduzir gastos variáveis.")
        if divida_total > 0:
            st.warning(f"**Priorizar dívidas:** saldo devedor de {formatar_reais(divida_total)}. Comece pelas dívidas com juros mais altos.")
        if falta_reserva > 0 and saldo_livre > 0:
            st.info(f"**Construir reserva:** faltam {formatar_reais(falta_reserva)}. Com aportes de {formatar_reais(saldo_livre)}/mês, a meta pode ser alcançada em aproximadamente {falta_reserva / saldo_livre:.1f} meses.")
        elif falta_reserva == 0 and divida_total == 0:
            st.success("**Base financeira sólida:** reserva completa e sem dívidas. Avalie os próximos investimentos conforme seu perfil de risco.")

        st.markdown("---")
        st.markdown("### Projeção patrimonial")
        taxa_anual = 0.06 if "Conservador" in risco else 0.08 if "Moderado" in risco else 0.10
        aporte_sim = max(saldo_livre, 0.0)
        st.caption(f"Estimativa com rentabilidade real de {taxa_anual * 100:.0f}% ao ano, acima da inflação. Valores ilustrativos, não garantidos.")
        cols = st.columns(4)
        for idx, anos in enumerate([5, 10, 20, 30]):
            futuro = simular_juros_compostos(reserva_atual, aporte_sim, taxa_anual, anos)
            cols[idx].metric(f"Em {anos} anos (idade: {idade + anos})", formatar_reais(futuro))

with tab4:
    st.subheader("Planilha com as respostas do cliente")
    st.caption("Exporte as respostas e os principais indicadores em um arquivo CSV, compatível com Excel.")
    if st.session_state.get("questionario_respostas_salvas"):
        despesa_total_csv = essenciais + estilo_vida + parcelas_dividas
        saldo_livre_csv = renda - despesa_total_csv
        patrimonio_liquido_csv = reserva_atual - divida_total
        meses_reserva_csv = 6 if ("CLT" in tipo_renda or "Aposentadoria" in tipo_renda) and dependentes == 0 else 12
        reserva_ideal_csv = (essenciais + parcelas_dividas) * meses_reserva_csv
        linhas_csv = [
            ("Cliente", nome),
            ("Idade", idade),
            ("Dependentes", dependentes),
            ("Fonte de renda", tipo_renda),
            ("Perfil de risco", risco),
            ("Objetivo financeiro", st.session_state.get("questionario_objetivo", "")),
            ("Renda líquida mensal (R$)", renda),
            ("Despesas essenciais mensais (R$)", essenciais),
            ("Despesas com estilo de vida mensais (R$)", estilo_vida),
            ("Parcelas de dívidas mensais (R$)", parcelas_dividas),
            ("Patrimônio investido (R$)", reserva_atual),
            ("Dívida total (R$)", divida_total),
            ("Despesas mensais totais (R$)", despesa_total_csv),
            ("Saldo mensal (R$)", saldo_livre_csv),
            ("Patrimônio líquido (R$)", patrimonio_liquido_csv),
            (f"Reserva ideal ({meses_reserva_csv} meses) (R$)", reserva_ideal_csv),
        ]
        arquivo = io.StringIO(newline="")
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(["Campo", "Resposta"])
        escritor.writerows(
            (campo, f"{valor:.2f}".replace(".", ",") if isinstance(valor, float) else valor)
            for campo, valor in linhas_csv
        )
        st.download_button(
            "Baixar planilha CSV",
            data="\ufeff" + arquivo.getvalue(),
            file_name="planejamento_financeiro.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.info("Responda e salve o questionário antes de gerar a planilha.")

with tab5:
    st.subheader("Perfil e objetivos")
    st.caption("Aba original preservada para futuras alterações.")
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Cliente", key="cliente_legacy")
        st.number_input("Idade", min_value=18, max_value=100, key="idade_legacy")
        st.number_input("Dependentes", min_value=0, max_value=15, key="dependentes_legacy")
    with col2:
        tipo_renda = st.selectbox(
            "Fonte de renda",
            ["CLT / Servidor", "Autônomo / Empresário", "Aposentadoria / Renda passiva"],
            key="tipo_renda_legacy"
        )
        st.selectbox(
            "Reação a uma queda de 15% nos investimentos",
            ["Conservador", "Moderado", "Arrojado"],
            help="Considere como reagiria a uma queda temporária no valor dos investimentos.",
            key="risco_legacy"
        )
