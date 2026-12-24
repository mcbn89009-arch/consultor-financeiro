import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Consultor Financeiro Analítico", page_icon="🔐", layout="wide")

# =================================================================
# SISTEMA DE AUTENTICAÇÃO
# =================================================================
def verificar_credenciais(usuario, senha):
    # Tenta carregar usuários dos Secrets do Streamlit (recomendado para produção)
    if "usuarios" in st.secrets:
        usuarios_validos = st.secrets["usuarios"]
    else:
        # Credenciais padrão para teste local (altere ou use st.secrets)
        usuarios_validos = {
            "admin": "1234",
            "cliente01": "financas2026"
        }
    return usuario in usuarios_validos and usuarios_validos[usuario] == senha

def tela_login():
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.title("🔐 Acesso Restrito")
        st.markdown("Insira suas credenciais fornecidas pelo seu consultor financeiro.")
        with st.form("form_login"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar no Sistema", use_container_width=True)

            if entrar:
                if verificar_credenciais(usuario.strip(), senha):
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_logado"] = usuario.strip()
                    st.rerun()
                else:
                    st.error("❌ Usuário ou senha incorretos.")

# Inicializa estado de sessão
if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

if not st.session_state["autenticado"]:
    tela_login()
    st.stop()  # Interrompe a execução aqui se não estiver logado

# =================================================================
# APLICATIVO PRINCIPAL (APÓS LOGIN)
# =================================================================
def simular_juros_compostos(valor_inicial, aporte_mensal, taxa_anual, anos):
    taxa_mensal = (1 + taxa_anual) ** (1 / 12) - 1
    montante = valor_inicial
    for _ in range(anos * 12):
        montante = (montante + aporte_mensal) * (1 + taxa_mensal)
    return montante

# Barra lateral com opção de Sair
with st.sidebar:
    st.success(f"👤 Conectado como: **{st.session_state['usuario_logado']}**")
    if st.button("🚪 Sair / Encerrar Sessão", use_container_width=True):
        st.session_state["autenticado"] = False
        st.session_state["usuario_logado"] = ""
        st.rerun()
    st.markdown("---")
    st.caption("Sistema Exclusivo de Planejamento Financeiro")

st.title("📊 Sistema Analítico de Planejamento Financeiro")
st.markdown("Preencha os dados nas abas abaixo para gerar o raio-X financeiro completo.")

tab1, tab2, tab3 = st.tabs(["1. Anamnese", "2. Orçamento e Patrimônio", "3. Diagnóstico e Plano"])

with tab1:
    st.subheader("Perfil Pessoal e Objetivos")
    col1, col2 = st.columns(2)
    with col1:
        nome = st.text_input("Nome do(a) cliente", value="Cliente")
        idade = st.number_input("Idade", min_value=18, max_value=100, value=30)
        dependentes = st.number_input("Número de dependentes financeiros", min_value=0, max_value=15, value=0)
    with col2:
        tipo_renda = st.selectbox(
            "Principal fonte de renda",
            ["CLT / Servidor Público (Previsível)", "Autônomo / Empresário (Variável)", "Aposentado / Renda Passiva"]
        )
        risco = st.selectbox(
            "Reação a uma queda de 15% nos investimentos em 1 mês",
            ["Conservador (Vendo tudo, não tolero perdas)", "Moderado (Aguardo recuperar)", "Arrojado (Compro mais barato)"]
        )

with tab2:
    st.subheader("Fluxo de Caixa Mensal e Balanço (R$)")
    col1, col2 = st.columns(2)
    with col1:
        renda = st.number_input("Renda líquida mensal total (R$)", min_value=0.0, value=5000.0, step=100.0)
        essenciais = st.number_input("Gastos Essenciais (moradia, contas, mercado, saúde)", min_value=0.0, value=2500.0, step=100.0)
        estilo_vida = st.number_input("Estilo de Vida (lazer, delivery, compras, streaming)", min_value=0.0, value=1200.0, step=50.0)
    with col2:
        parcelas_dividas = st.number_input("Parcelas mensais de dívidas/empréstimos (R$)", min_value=0.0, value=0.0, step=50.0)
        reserva_atual = st.number_input("Patrimônio líquido/investido atual (R$)", min_value=0.0, value=10000.0, step=500.0)
        divida_total = st.number_input("Saldo devedor total (cartão, empréstimos) (R$)", min_value=0.0, value=0.0, step=500.0)

with tab3:
    if renda <= 0:
        st.warning("Informe uma renda líquida maior que zero na aba 'Orçamento e Patrimônio'.")
    else:
        despesa_total = essenciais + estilo_vida + parcelas_dividas
        saldo_livre = renda - despesa_total
        patrimonio_liquido = reserva_atual - divida_total

        pct_essenciais = (essenciais / renda) * 100
        pct_estilo = (estilo_vida / renda) * 100
        pct_dividas = (parcelas_dividas / renda) * 100
        taxa_poupanca = (saldo_livre / renda) * 100

        meses_reserva = 6 if ("CLT" in tipo_renda or "Aposentado" in tipo_renda) and dependentes == 0 else 12
        custo_base = essenciais + parcelas_dividas
        reserva_ideal = custo_base * meses_reserva
        cobertura_meses = (reserva_atual / custo_base) if custo_base > 0 else 0
        falta_reserva = max(0.0, reserva_ideal - reserva_atual)

        if saldo_livre < 0 or pct_dividas > 20 or divida_total > (renda * 3):
            perfil = "ENDIVIDADO / DEFICITÁRIO"
            cor_perfil = "error"
        elif reserva_atual < reserva_ideal:
            perfil = "EQUILIBRADO EM CONSTRUÇÃO"
            cor_perfil = "warning"
        elif taxa_poupanca >= 20 and reserva_atual >= reserva_ideal:
            perfil = "INVESTIDOR CONSTRUTOR DE RIQUEZA"
            cor_perfil = "success"
        else:
            perfil = "POUPADOR CONSERVADOR"
            cor_perfil = "info"

        st.subheader(f"Diagnóstico Financeiro: {nome}")
        getattr(st, cor_perfil)(f"**Perfil Classificado:** {perfil}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Saldo Livre Mensal", f"R$ {saldo_livre:,.2f}", f"{taxa_poupanca:.1f}% da renda")
        m2.metric("Patrimônio Líquido", f"R$ {patrimonio_liquido:,.2f}")
        m3.metric(f"Reserva Ideal ({meses_reserva}m)", f"R$ {reserva_ideal:,.2f}")
        m4.metric("Cobertura Atual", f"{cobertura_meses:.1f} meses")

        st.markdown("---")
        st.markdown("### 1. Distribuição do Orçamento (Meta 50 / 30 / 20)")
        st.write(f"**Essenciais:** {pct_essenciais:.1f}% (Meta: até 50%)")
        st.progress(min(pct_essenciais / 100, 1.0))
        st.write(f"**Estilo de Vida:** {pct_estilo:.1f}% (Meta: até 30%)")
        st.progress(min(pct_estilo / 100, 1.0))
        st.write(f"**Dívidas:** {pct_dividas:.1f}% (Meta: 0%)")
        st.progress(min(pct_dividas / 100, 1.0))

        st.markdown("---")
        st.markdown("### 2. Plano de Ação Recomendado")
        if saldo_livre < 0:
            st.error(f"🚨 **Estancar Sangria:** Déficit mensal de R$ {abs(saldo_livre):,.2f}. Corte gastos de estilo de vida imediatamente.")
        if divida_total > 0:
            st.warning(f"💳 **Ataque às Dívidas:** Quite os R$ {divida_total:,.2f} priorizando os maiores juros antes de investir.")
        if falta_reserva > 0 and saldo_livre > 0:
            st.info(f"🛡️ **Construir Reserva:** Faltam R$ {falta_reserva:,.2f}. Aportando R$ {saldo_livre:,.2f}/mês em Tesouro Selic ou CDB 100% CDI, você conclui em ~{falta_reserva/saldo_livre:.1f} meses.")
        elif falta_reserva == 0 and divida_total == 0:
            st.success("✅ **Base Sólida:** Sua reserva está completa e sem dívidas. Direcione os aportes para multiplicação de patrimônio conforme seu perfil de risco.")

        st.markdown("---")
        st.markdown("### 3. Projeção Patrimonial (Juros Compostos Reais)")
        taxa_anual = 0.06 if "Conservador" in risco else 0.08 if "Moderado" in risco else 0.10
        aporte_sim = max(saldo_livre, 0.0)
        st.caption(f"Simulação considerando rentabilidade real de {taxa_anual*100:.0f}% a.a. acima da inflação.")
        cols = st.columns(4)
        for idx, anos in enumerate([5, 10, 20, 30]):
            futuro = simular_juros_compostos(reserva_atual, aporte_sim, taxa_anual, anos)
            cols[idx].metric(f"Em {anos} anos ({idade+anos} anos)", f"R$ {futuro:,.2f}")
