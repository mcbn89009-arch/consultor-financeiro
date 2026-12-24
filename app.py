import io

import streamlit as st
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill


st.set_page_config(page_title="Planejamento Financeiro", layout="wide")

st.markdown(
    """
    <style>
    :root {
        --ink: #1d3029;
        --muted: #687871;
        --surface: #ffffff;
        --line: #e1e9e5;
        --accent: #1f6b52;
        --canvas: #f5f8f6;
    }
    .block-container {
        max-width: 1200px;
        padding: 2rem 1.5rem 3rem;
        box-sizing: border-box;
    }
    .st-key-login-card {
        width: 100%;
        max-width: 460px;
        margin: 8vh auto 0;
        box-sizing: border-box;
        padding: 0 0.25rem;
    }
    .st-key-login-card [data-testid="stForm"] {
        padding: 1.25rem 1.25rem 1.1rem;
    }
    .st-key-login-card h1 {
        margin-top: 0.35rem;
        margin-bottom: 1rem;
        font-size: 2.25rem;
        text-align: left;
    }
    .st-key-login-card [data-testid="stFormSubmitButton"] button {
        min-height: 44px;
        font-weight: 600;
    }
    [data-testid="stAppViewContainer"] { background: var(--canvas); color: var(--ink); }
    section[data-testid="stSidebar"] { background: #edf3f0; border-right: 1px solid var(--line); }
    h1 {
        line-height: 1.2;
        overflow-wrap: anywhere;
    }
    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: 1rem;
    }
    [data-testid="stForm"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 1.25rem;
        box-sizing: border-box;
    }
    @media (max-width: 640px) {
        .block-container { padding: 1.25rem 1rem 2rem; }
        h1 { font-size: 1.7rem; }
        [data-testid="stForm"] { padding: 1rem; }
        .st-key-login-card {
            max-width: 100%;
            margin-top: 2.5vh;
        }
        .st-key-login-card h1 { font-size: 1.7rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def reais(valor):
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


def verificar_credenciais(usuario, senha):
    usuarios_padrao = {
        "admin": "1234",
        "cliente01": "financas2026",
    }
    try:
        usuarios = st.secrets.get("usuarios", usuarios_padrao)
    except st.errors.StreamlitSecretNotFoundError:
        usuarios = usuarios_padrao
    return usuario in usuarios and usuarios[usuario] == senha


def login():
    with st.container(key="login-card"):
        st.caption("CONSULTORIA FINANCEIRA")
        st.title("Acesso à plataforma")
        with st.form("login"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar", use_container_width=True)
        if entrar:
            if verificar_credenciais(usuario.strip(), senha):
                st.session_state.autenticado = True
                st.session_state.usuario = usuario.strip()
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos.")


if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    login()
    st.stop()


PADRAO = {
    "nome": "Cliente",
    "idade": 30,
    "dependentes": 0,
    "tipo_renda": "CLT / Servidor",
    "risco": "Conservador",
    "renda": 5000.0,
    "essenciais": 2500.0,
    "estilo": 1200.0,
    "parcelas": 0.0,
    "reserva": 10000.0,
    "divida": 0.0,
    "objetivo": "",
    "meta": 50000.0,
    "prazo_meses": 36,
}

for campo, valor in PADRAO.items():
    st.session_state.setdefault(f"q_{campo}", valor)
    st.session_state.setdefault(f"b_{campo}", valor)


def dados_atuais():
    return {campo: st.session_state[f"b_{campo}"] for campo in PADRAO}


def sincronizar_questionario():
    for campo in PADRAO:
        st.session_state[f"q_{campo}"] = st.session_state[f"b_{campo}"]


def sincronizar_orcamento():
    for campo in PADRAO:
        st.session_state[f"b_{campo}"] = st.session_state[f"q_{campo}"]


def salvar_questionario():
    nome = st.session_state.q_nome.strip()
    if not nome:
        st.session_state.questionario_status = ("error", "Informe como podemos chamar você.")
        return

    st.session_state.q_nome = nome
    sincronizar_orcamento()
    st.session_state.questionario_status = ("success", "Questionário salvo e orçamento atualizado.")


def salvar_orcamento():
    nome = st.session_state.b_nome.strip()
    if not nome:
        st.session_state.orcamento_status = ("error", "Informe o nome do cliente.")
        return

    st.session_state.b_nome = nome
    sincronizar_questionario()
    st.session_state.orcamento_status = ("success", "Orçamento atualizado em todo o planejamento.")


def importar_campos_encontrados():
    for campo, valor in st.session_state.importacao_encontrados.items():
        st.session_state[f"b_{campo}"] = valor
    sincronizar_questionario()
    st.session_state.importacao_status = ("success", "Dados importados para o orçamento.")


def obter_diagnostico(dados):
    renda = dados["renda"]
    despesas = dados["essenciais"] + dados["estilo"] + dados["parcelas"]
    saldo = renda - despesas
    patrimonio = dados["reserva"] - dados["divida"]
    depende = dados["dependentes"] > 0
    meses_reserva = 12 if depende or "Autônomo" in dados["tipo_renda"] else 6
    reserva_ideal = (dados["essenciais"] + dados["parcelas"]) * meses_reserva
    return {
        "despesas": despesas,
        "saldo": saldo,
        "patrimonio": patrimonio,
        "meses_reserva": meses_reserva,
        "reserva_ideal": reserva_ideal,
    }


def criar_plano_financeiro(dados, indicador):
    meta = max(dados["meta"], 0.0)
    prazo = max(dados["prazo_meses"], 1)
    falta = max(0.0, meta - dados["reserva"])
    aporte_sugerido = falta / prazo
    aporte_disponivel = max(indicador["saldo"], 0.0)

    if falta == 0:
        status = "Meta já alcançada"
        viavel = True
    elif aporte_sugerido <= aporte_disponivel:
        status = "Meta viável"
        viavel = True
    else:
        status = "Meta exige ajuste"
        viavel = False

    meses_previstos = 0 if falta == 0 else (
        int((falta + aporte_disponivel - 1) // aporte_disponivel)
        if aporte_disponivel > 0 else 0
    )
    return {
        "falta": falta,
        "aporte_sugerido": aporte_sugerido,
        "aporte_disponivel": aporte_disponivel,
        "meses_previstos": meses_previstos,
        "status": status,
        "viavel": viavel,
    }


def criar_workbook(dados=None, workbook_base=None):
    dados = dados or dados_atuais()
    indicador = obter_diagnostico(dados)
    plano = criar_plano_financeiro(dados, indicador)

    if workbook_base is None:
        wb = Workbook()
        wb.remove(wb.active)
    else:
        wb = workbook_base

    if "Planejamento Financeiro" in wb.sheetnames:
        del wb["Planejamento Financeiro"]
    ws = wb.create_sheet("Planejamento Financeiro")

    linhas = [
        ("PLANEJAMENTO FINANCEIRO", ""),
        ("Campo", "Resposta"),
        ("Cliente", dados["nome"]),
        ("Idade", dados["idade"]),
        ("Dependentes", dados["dependentes"]),
        ("Tipo de renda", dados["tipo_renda"]),
        ("Perfil de risco", dados["risco"]),
        ("Objetivo financeiro", dados["objetivo"]),
        ("Renda líquida mensal (R$)", dados["renda"]),
        ("Despesas essenciais mensais (R$)", dados["essenciais"]),
        ("Estilo de vida mensal (R$)", dados["estilo"]),
        ("Parcelas de dívidas mensais (R$)", dados["parcelas"]),
        ("Patrimônio investido (R$)", dados["reserva"]),
        ("Dívida total (R$)", dados["divida"]),
        ("Meta financeira (R$)", dados["meta"]),
        ("Prazo da meta (meses)", dados["prazo_meses"]),
        ("Despesas mensais totais (R$)", indicador["despesas"]),
        ("Saldo mensal (R$)", indicador["saldo"]),
        ("Patrimônio líquido (R$)", indicador["patrimonio"]),
        (f"Reserva ideal ({indicador['meses_reserva']} meses) (R$)", indicador["reserva_ideal"]),
        ("Valor restante da meta (R$)", plano["falta"]),
        ("Aporte mensal sugerido (R$)", plano["aporte_sugerido"]),
        ("Situação da meta", plano["status"]),
    ]

    for linha in linhas:
        ws.append(linha)

    ws["A1"].font = Font(size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="1F6B52")
    ws.merge_cells("A1:B1")
    for celula in ws[2]:
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = PatternFill("solid", fgColor="687871")

    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 28
    for linha in range(3, ws.max_row + 1):
        valor = ws.cell(row=linha, column=2).value
        if isinstance(valor, (int, float)) and ws.cell(row=linha, column=1).value != "Prazo da meta (meses)":
            ws.cell(row=linha, column=2).number_format = 'R$ #,##0.00'
    ws.freeze_panes = "A3"

    saida = io.BytesIO()
    wb.save(saida)
    saida.seek(0)
    return saida


def importar_dados_excel(upload):
    wb = load_workbook(upload, data_only=False)
    mapa = {
        "Cliente": "nome",
        "Idade": "idade",
        "Dependentes": "dependentes",
        "Tipo de renda": "tipo_renda",
        "Fonte de renda": "tipo_renda",
        "Perfil de risco": "risco",
        "Objetivo financeiro": "objetivo",
        "Renda líquida mensal (R$)": "renda",
        "Despesas essenciais mensais (R$)": "essenciais",
        "Estilo de vida mensal (R$)": "estilo",
        "Despesas com estilo de vida mensais (R$)": "estilo",
        "Parcelas de dívidas mensais (R$)": "parcelas",
        "Patrimônio investido (R$)": "reserva",
        "Dívida total (R$)": "divida",
        "Meta financeira (R$)": "meta",
        "Prazo da meta (meses)": "prazo_meses",
    }
    encontrados = {}
    campos_numericos = {
        "idade", "dependentes", "renda", "essenciais", "estilo",
        "parcelas", "reserva", "divida", "meta", "prazo_meses",
    }
    campos_texto = {"nome", "tipo_renda", "risco", "objetivo"}
    for ws in wb.worksheets:
        for linha in ws.iter_rows():
            if len(linha) < 2:
                continue
            campo = str(linha[0].value).strip() if linha[0].value is not None else ""
            if campo in mapa and linha[1].value is not None:
                chave = mapa[campo]
                valor = linha[1].value
                if chave in campos_numericos:
                    try:
                        texto = str(valor).replace("R$", "").replace(" ", "")
                        if "," in texto and "." in texto:
                            if texto.rfind(",") > texto.rfind("."):
                                texto = texto.replace(".", "").replace(",", ".")
                            else:
                                texto = texto.replace(",", "")
                        elif "," in texto:
                            texto = texto.replace(".", "").replace(",", ".")
                        elif "." in texto:
                            partes = texto.split(".")
                            if len(partes[-1]) == 3 and all(len(parte) == 3 for parte in partes[1:]):
                                texto = "".join(partes)
                        valor = float(texto)
                        valor = int(valor) if chave in {"idade", "dependentes"} else valor
                    except (TypeError, ValueError):
                        continue
                elif chave in campos_texto:
                    valor = str(valor).strip()

                if chave == "idade" and not 18 <= valor <= 100:
                    continue
                if chave == "dependentes" and not 0 <= valor <= 15:
                    continue
                if chave == "prazo_meses" and not 1 <= valor <= 600:
                    continue
                if chave in {"renda", "essenciais", "estilo", "parcelas", "reserva", "divida", "meta"} and valor < 0:
                    continue
                if chave == "tipo_renda" and valor not in {
                    "CLT / Servidor",
                    "Autônomo / Empresário",
                    "Aposentadoria / Renda passiva",
                }:
                    continue
                if chave == "risco" and valor not in {"Conservador", "Moderado", "Arrojado"}:
                    continue
                encontrados[chave] = valor
    return wb, encontrados


with st.sidebar:
    st.caption("SESSÃO ATIVA")
    st.markdown(f"**{st.session_state.usuario}**")
    if st.button("Sair da conta", use_container_width=True):
        st.session_state.autenticado = False
        st.session_state.usuario = ""
        st.rerun()

st.caption("CONSULTORIA FINANCEIRA")
st.title("Planejamento financeiro")

tab_questionario, tab_orcamento, tab_diagnostico, tab_plano, tab_planilhas = st.tabs(
    ["Questionário", "Orçamento", "Diagnóstico", "Plano financeiro", "Criar planilhas"]
)

with tab_questionario:
    st.subheader("Conheça sua situação financeira")
    with st.form("questionario"):
        nome = st.text_input("Como podemos chamar você?", key="q_nome")
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Idade", min_value=18, max_value=100, key="q_idade")
            st.selectbox(
                "Como você recebe sua renda?",
                ["CLT / Servidor", "Autônomo / Empresário", "Aposentadoria / Renda passiva"],
                key="q_tipo_renda",
            )
            st.number_input("Renda líquida mensal (R$)", min_value=0.0, step=100.0, key="q_renda")
            st.number_input("Despesas essenciais (R$)", min_value=0.0, step=100.0, key="q_essenciais")
            st.number_input("Estilo de vida (R$)", min_value=0.0, step=50.0, key="q_estilo")
        with col2:
            st.number_input("Dependentes", min_value=0, max_value=15, key="q_dependentes")
            st.selectbox(
                "Reação a uma queda de 15% nos investimentos",
                ["Conservador", "Moderado", "Arrojado"],
                key="q_risco",
            )
            st.number_input("Parcelas de dívidas (R$)", min_value=0.0, step=50.0, key="q_parcelas")
            st.number_input("Patrimônio investido (R$)", min_value=0.0, step=500.0, key="q_reserva")
            st.number_input("Dívida total (R$)", min_value=0.0, step=500.0, key="q_divida")
            st.number_input("Meta financeira (R$)", min_value=0.0, step=1000.0, key="q_meta")
            st.number_input("Prazo da meta (meses)", min_value=1, max_value=600, step=1, key="q_prazo_meses")
        st.text_input("Principal objetivo financeiro", key="q_objetivo")
        st.form_submit_button(
            "Salvar questionário",
            type="primary",
            use_container_width=True,
            on_click=salvar_questionario,
        )

    status = st.session_state.pop("questionario_status", None)
    if status:
        getattr(st, status[0])(status[1])

with tab_orcamento:
    st.subheader("Orçamento mensal e patrimônio")
    st.caption("Todos os campos podem ser alterados diretamente nesta aba.")
    with st.form("orcamento"):
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Nome do cliente", key="b_nome")
            st.number_input("Idade", min_value=18, max_value=100, key="b_idade")
            st.number_input("Dependentes", min_value=0, max_value=15, key="b_dependentes")
            st.selectbox(
                "Tipo de renda",
                ["CLT / Servidor", "Autônomo / Empresário", "Aposentadoria / Renda passiva"],
                key="b_tipo_renda",
            )
            st.selectbox(
                "Perfil de risco",
                ["Conservador", "Moderado", "Arrojado"],
                key="b_risco",
            )
            st.text_input("Objetivo financeiro", key="b_objetivo")
        with col2:
            st.number_input("Renda líquida mensal (R$)", min_value=0.0, step=100.0, key="b_renda")
            st.number_input("Despesas essenciais (R$)", min_value=0.0, step=100.0, key="b_essenciais")
            st.number_input("Estilo de vida (R$)", min_value=0.0, step=50.0, key="b_estilo")
            st.number_input("Parcelas de dívidas (R$)", min_value=0.0, step=50.0, key="b_parcelas")
            st.number_input("Patrimônio investido (R$)", min_value=0.0, step=500.0, key="b_reserva")
            st.number_input("Dívida total (R$)", min_value=0.0, step=500.0, key="b_divida")
            st.number_input("Meta financeira (R$)", min_value=0.0, step=1000.0, key="b_meta")
            st.number_input("Prazo da meta (meses)", min_value=1, max_value=600, step=1, key="b_prazo_meses")
        st.form_submit_button(
            "Salvar alterações",
            type="primary",
            use_container_width=True,
            on_click=salvar_orcamento,
        )

    status = st.session_state.pop("orcamento_status", None)
    if status:
        getattr(st, status[0])(status[1])

with tab_diagnostico:
    dados = dados_atuais()
    indicador = obter_diagnostico(dados)
    if dados["renda"] <= 0:
        st.warning("Informe uma renda mensal maior que zero no orçamento.")
    else:
        pct_essenciais = dados["essenciais"] / dados["renda"] * 100
        pct_estilo = dados["estilo"] / dados["renda"] * 100
        pct_dividas = dados["parcelas"] / dados["renda"] * 100

        st.subheader(f"Diagnóstico de {dados['nome']}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Saldo mensal", reais(indicador["saldo"]), f"{indicador['saldo'] / dados['renda'] * 100:.1f}% da renda")
        m2.metric("Patrimônio líquido", reais(indicador["patrimonio"]))
        m3.metric("Reserva ideal", reais(indicador["reserva_ideal"]))
        m4.metric("Cobertura atual", f"{dados['reserva'] / max(dados['essenciais'] + dados['parcelas'], 1):.1f} meses")

        st.markdown("### Distribuição da renda")
        st.write(f"Essenciais: {pct_essenciais:.1f}%")
        st.progress(min(pct_essenciais / 100, 1.0))
        st.write(f"Estilo de vida: {pct_estilo:.1f}%")
        st.progress(min(pct_estilo / 100, 1.0))
        st.write(f"Dívidas: {pct_dividas:.1f}%")
        st.progress(min(pct_dividas / 100, 1.0))

        st.markdown("### Plano de ação")
        if indicador["saldo"] < 0:
            st.error(f"Déficit mensal de {reais(abs(indicador['saldo']))}. Revise gastos antes de investir.")
        if dados["divida"] > 0:
            st.warning(f"Saldo devedor: {reais(dados['divida'])}. Priorize dívidas com juros mais altos.")
        falta = max(0.0, indicador["reserva_ideal"] - dados["reserva"])
        if falta > 0 and indicador["saldo"] > 0:
            prazo = falta / indicador["saldo"]
            st.info(f"Faltam {reais(falta)} para completar a reserva. Com o saldo atual, a meta leva cerca de {prazo:.1f} meses.")
        elif falta == 0:
            st.success("Reserva concluída. Avalie investimentos conforme o perfil de risco.")

        st.markdown("### Projeção patrimonial")
        taxa = 0.06 if dados["risco"] == "Conservador" else 0.08 if dados["risco"] == "Moderado" else 0.10
        cols = st.columns(4)
        for col, anos in zip(cols, [5, 10, 20, 30]):
            montante = dados["reserva"]
            taxa_mensal = (1 + taxa) ** (1 / 12) - 1
            for _ in range(anos * 12):
                montante = (montante + max(indicador["saldo"], 0.0)) * (1 + taxa_mensal)
            col.metric(f"Em {anos} anos", reais(montante))

with tab_plano:
    dados = dados_atuais()
    indicador = obter_diagnostico(dados)
    plano = criar_plano_financeiro(dados, indicador)

    st.subheader("Plano financeiro personalizado")
    st.caption("A meta é calculada com o patrimônio atual e o saldo mensal disponível.")

    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Meta", reais(dados["meta"]))
    p2.metric("Prazo", f"{dados['prazo_meses']} meses")
    p3.metric("Aporte sugerido", reais(plano["aporte_sugerido"]))
    p4.metric("Status", plano["status"])

    if dados["renda"] <= 0:
        st.warning("Informe uma renda mensal válida para montar o plano.")
    elif plano["viavel"]:
        st.success(
            f"Você pode alcançar a meta guardando {reais(plano['aporte_sugerido'])} por mês "
            f"dentro do prazo escolhido."
        )
    else:
        necessidade = plano["aporte_sugerido"] - plano["aporte_disponivel"]
        st.error(
            f"O aporte sugerido excede o saldo disponível em {reais(necessidade)} por mês. "
            "Aumente a renda, reduza gastos ou amplie o prazo da meta."
        )

    st.markdown("### Cronograma mensal")
    if plano["falta"] == 0:
        st.info("Não há saldo restante para concluir esta meta.")
    else:
        patrimonio = dados["reserva"]
        aporte = max(plano["aporte_disponivel"], 0.0)
        prazo_ativacao = max(dados["prazo_meses"], 1)
        cronograma = []
        for mes in range(1, prazo_ativacao + 1):
            patrimonio += aporte
            cronograma.append({
                "Mês": mes,
                "Patrimônio projetado": reais(patrimonio),
                "Meta restante": reais(max(0.0, dados["meta"] - patrimonio)),
            })
            if patrimonio >= dados["meta"]:
                break
        if cronograma:
            st.dataframe(cronograma, use_container_width=True, hide_index=True)

with tab_planilhas:
    st.subheader("Criar ou atualizar planilhas")
    st.caption("Gere um novo Excel ou use um arquivo existente como base.")

    arquivo_importado = st.file_uploader(
        "Excel existente (opcional)",
        type=["xlsx"],
        help="A aba Planejamento Financeiro será criada ou substituída no arquivo.",
    )

    col1, col2 = st.columns(2)
    if arquivo_importado:
        try:
            wb_base, encontrados = importar_dados_excel(arquivo_importado)
            if encontrados:
                st.session_state.importacao_encontrados = encontrados
                st.caption(f"{len(encontrados)} campos encontrados no Excel.")
                st.button("Importar campos encontrados", on_click=importar_campos_encontrados)
            else:
                st.info("Nenhum campo reconhecido foi encontrado. Você ainda pode adicionar o planejamento ao arquivo.")
        except Exception as exc:
            st.error(f"Não foi possível ler o Excel: {exc}")
            wb_base = None
    else:
        wb_base = None

    status = st.session_state.pop("importacao_status", None)
    if status:
        getattr(st, status[0])(status[1])

    dados = dados_atuais()
    workbook_novo = criar_workbook(dados, wb_base)
    with col1:
        st.download_button(
            "Baixar planilha Excel",
            data=workbook_novo.getvalue(),
            file_name="planejamento_financeiro.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with col2:
        modelo = criar_workbook(PADRAO, None)
        st.download_button(
            "Baixar modelo vazio",
            data=modelo.getvalue(),
            file_name="modelo_planejamento_financeiro.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
