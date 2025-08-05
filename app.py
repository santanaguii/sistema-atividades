import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from streamlit_calendar import calendar

# === CONFIGURAÇÕES INICIAIS ===
st.set_page_config(page_title="Acompanhamento de Atividades", layout="wide")
st.title("📋 Acompanhamento de Atividades")

# === ARQUIVO CSV ===
ARQUIVO_CSV = "tarefas.csv"

# === FUNÇÃO PARA CARREGAR DADOS ===
def carregar_dados():
    if os.path.exists(ARQUIVO_CSV):
        return pd.read_csv(ARQUIVO_CSV)
    else:
        return pd.DataFrame(columns=[
            "operacao", "atividade", "responsavel", "data_insercao", "data_conclusao",
            "data_reprogramacao", "observacao", "classificacao", "status", "prioridade"
        ])

df = carregar_dados()

col_esq, col_dir = st.columns([2, 1])

with col_dir:
    # === IDENTIFICAR TAREFAS ATRASADAS ===
    hoje = datetime.today().date()
    df['data_conclusao_dt'] = pd.to_datetime(df['data_conclusao'], format="%d/%m/%Y", errors='coerce')
    atrasadas = df[
        (df['status'] == 'Em Andamento') &
        (df['data_conclusao_dt'].notna()) &
        (df['data_conclusao_dt'].dt.date < hoje)
    ]

    # === NOTIFICAÇÃO SE HOUVER TAREFAS ATRASADAS ===
    if not atrasadas.empty:
        st.warning(f"⚠️ Existe(m) {len(atrasadas)} tarefa(s) atrasada(s). Verifique os prazos!")

    # === LISTA SIMPLES DE ATIVIDADES EM ATRASO ===
    if not atrasadas.empty:
        with st.expander("📌 Ver atividades em atraso"):
            for _, row in atrasadas.iterrows():
                st.markdown(f"""
    <div style='
        background-color: #fff8f0;
        border-left: 6px solid #e74c3c;
        padding: 8px 12px;
        margin-bottom: 10px;
        border-radius: 6px;
    '>
        <b style='color: #c0392b;'>🔴 {row['atividade']}</b><br>
        <small>🏷️ <b>Operação:</b> {row['operacao']} &nbsp;&nbsp; 👤 <b>Responsável:</b> {row['responsavel']} &nbsp;&nbsp; 📅 <b>Prazo:</b> {row['data_conclusao']}</small>
    </div>
    """, unsafe_allow_html=True)

with col_esq:
    # === LIMPAR CAMPOS SE SOLICITADO ===
    if "limpar_campos" in st.session_state and st.session_state.limpar_campos:
        st.session_state.cad_operacao = ""
        st.session_state.cad_atividade = ""
        st.session_state.cad_responsavel = ""
        st.session_state.cad_classificacao = "Ágil"
        st.session_state.cad_prioridade = "Alta"
        st.session_state.cad_data_prevista = datetime.today().date()
        st.session_state.cad_observacao = ""
        st.session_state.limpar_campos = False
        st.rerun()

    # === INICIALIZA CAMPOS SE NÃO EXISTIREM ===
    if "cad_operacao" not in st.session_state:
        st.session_state.cad_operacao = ""
    if "cad_atividade" not in st.session_state:
        st.session_state.cad_atividade = ""
    if "cad_responsavel" not in st.session_state:
        st.session_state.cad_responsavel = ""
    if "cad_classificacao" not in st.session_state:
        st.session_state.cad_classificacao = "Ágil"
    if "cad_prioridade" not in st.session_state:
        st.session_state.cad_prioridade = "Alta"
    if "cad_data_prevista" not in st.session_state:
        st.session_state.cad_data_prevista = datetime.today().date()
    if "cad_observacao" not in st.session_state:
        st.session_state.cad_observacao = ""

    st.info("➕ Cadastrar uma Nova Tarefa")

    # === FORMULÁRIO DE CADASTRO ===
    with st.expander("➕ Nova Atividade"):
        col1, col2, col3 = st.columns(3)
        col1.text_input("Operação", key="cad_operacao")
        col2.text_input("Atividade", key="cad_atividade")
        col3.text_input("Responsável", key="cad_responsavel")

        col4, col5 = st.columns(2)
        col4.selectbox("Classificação", ["Ágil", "Extensa", "Acompanhamento", "Recorrente"], key="cad_classificacao")
        col5.selectbox("Prioridade", ["Alta", "Média", "Baixa"], key="cad_prioridade")

        col6, col7 = st.columns(2)
        col6.date_input("Data prevista para conclusão", key="cad_data_prevista", format="DD/MM/YYYY")
        col7.text_area("Observações", key="cad_observacao")

        col_cad, col_limpar = st.columns(2)
        if col_cad.button("✅ Cadastrar"):
            nova_atividade = {
                "operacao": st.session_state.cad_operacao,
                "atividade": st.session_state.cad_atividade,
                "responsavel": st.session_state.cad_responsavel,
                "data_insercao": datetime.today().strftime("%d/%m/%Y"),
                "data_conclusao": st.session_state.cad_data_prevista.strftime("%d/%m/%Y"),
                "data_reprogramacao": "",
                "observacao": st.session_state.cad_observacao,
                "classificacao": st.session_state.cad_classificacao,
                "status": "Em Andamento",
                "prioridade": st.session_state.cad_prioridade
            }
            df = pd.concat([df, pd.DataFrame([nova_atividade])], ignore_index=True)
            df.to_csv(ARQUIVO_CSV, index=False)
            st.success("✅ Atividade cadastrada com sucesso!")

        if col_limpar.button("🧹 Limpar campos"):
            st.session_state.limpar_campos = True

# === FILTROS ===
st.markdown("### 🔍 Filtros")
col1, col2, col3 = st.columns(3)
status_filtro = col1.selectbox("Status", ["Todos", "Em Andamento", "Concluída"], index=1)
prioridade_filtro = col2.selectbox("Prioridade", ["Todos", "Alta", "Média", "Baixa"])
classificacao_filtro = col3.selectbox("Classificação", ["Todos", "Ágil", "Extensa", "Acompanhamento", "Recorrente"])

df_filtrado = df.copy()
if status_filtro != "Todos":
    df_filtrado = df_filtrado[df_filtrado["status"] == status_filtro]
if prioridade_filtro != "Todos":
    df_filtrado = df_filtrado[df_filtrado["prioridade"] == prioridade_filtro]
if classificacao_filtro != "Todos":
    df_filtrado = df_filtrado[df_filtrado["classificacao"] == classificacao_filtro]

# === FUNÇÃO PARA CLONAR RECORRENTE ===
def duplicar_recorrente(row):
    try:
        nova_data = datetime.strptime(row['data_conclusao'], "%d/%m/%Y") + timedelta(days=30)
        nova_linha = row.copy()
        nova_linha['data_insercao'] = datetime.today().strftime("%d/%m/%Y")
        nova_linha['data_conclusao'] = nova_data.strftime("%d/%m/%Y")
        nova_linha['status'] = "Em Andamento"
        return nova_linha
    except:
        return None

# === CONCLUIR RECORRENTE ===
def concluir_recorrente(row_index):
    global df
    linha = df.loc[row_index]
    df.at[row_index, "status"] = "Concluída"
    nova_linha = duplicar_recorrente(linha)
    if nova_linha is not None:
        df = pd.concat([df, pd.DataFrame([nova_linha])], ignore_index=True)
    df.to_csv(ARQUIVO_CSV, index=False)
    st.rerun()

# === LISTA DE EXTENSAS + AGÍS ===
st.markdown("### 🧾 Atividades Extensas e Ágeis")

col_esq, col_dir = st.columns([3.5, 1.5])

with col_esq:
    for tipo in ["Extensa", "Ágil"]:
        subtipo_df = df_filtrado[df_filtrado["classificacao"] == tipo].copy()
        if not subtipo_df.empty:
            st.markdown(f"#### {tipo}")
            col1, col2, col3, col4 = st.columns([1, 3.9, 1.5, 2.4])
            col1.markdown("**Operação**")
            col2.markdown("**Atividade**")
            col3.markdown("**Data Conclusão**")
            col4.markdown("**Ações**")

            for _, row in subtipo_df.iterrows():
                row_id = f"{tipo.lower()}_{row.name}"
                col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 3.9, 1.5, 0.6, 0.6, 0.6, 0.6])
                col1.markdown(row["operacao"])
                col2.markdown(row["atividade"] if pd.notna(row["atividade"]) else "—")
                col3.markdown(row["data_conclusao"])

                key_concluir = f"concluir_{row_id}"
                key_confirma_concluir = f"confirmar_concluir_{row_id}"

                if key_confirma_concluir not in st.session_state:
                    st.session_state[key_confirma_concluir] = False

                if not st.session_state[key_confirma_concluir]:
                    if col4.button("✅", key=key_concluir):
                        st.session_state[key_confirma_concluir] = True
                else:
                    col4.markdown("Confirmar?")
                    col_c1, col_c2 = col4.columns(2)
                    if col_c1.button("✔️", key=f"sim_concluir_{row_id}"):
                        df.at[row.name, 'status'] = "Concluída"
                        df.at[row.name, 'data_conclusao'] = datetime.today().strftime("%d/%m/%Y")
                        df.to_csv(ARQUIVO_CSV, index=False)
                        st.session_state[key_confirma_concluir] = False
                        st.rerun()
                    if col_c2.button("✖️", key=f"nao_concluir_{row_id}"):
                        st.session_state[key_confirma_concluir] = False

                key_reprog_toggle = f"reprog_show_{row_id}"
                if col5.button("🔁", key=f"btn_reprog_{row_id}"):
                    st.session_state[key_reprog_toggle] = not st.session_state.get(key_reprog_toggle, False)

                if st.session_state.get(key_reprog_toggle, False):
                    col_r1, col_r2, col_r3 = st.columns([2, 1, 1])
                    nova_data = col_r1.date_input("📅 Nova data", key=f"nova_data_{row_id}", format="DD/MM/YYYY")
                    if col_r2.button("💾 Confirmar", key=f"confirmar_reprog_{row_id}"):
                        data_antiga = row["data_conclusao"]
                        nova_data_formatada = nova_data.strftime("%d/%m/%Y")
                        df.at[row.name, 'data_conclusao'] = nova_data_formatada
                        if pd.isna(row["data_reprogramacao"]) or row["data_reprogramacao"] == "":
                            df.at[row.name, 'data_reprogramacao'] = data_antiga
                        else:
                            df.at[row.name, 'data_reprogramacao'] += f" | {data_antiga}"
                        df.to_csv(ARQUIVO_CSV, index=False)
                        st.success("📅 Reprogramado!")
                        st.rerun()
                    if col_r3.button("✖️ Cancelar", key=f"cancelar_reprog_{row_id}"):
                        st.session_state[key_reprog_toggle] = False
                        st.rerun()

                key_cancelar = f"cancelar_{row_id}"
                key_confirma_excluir = f"confirmar_excluir_{row_id}"

                if key_confirma_excluir not in st.session_state:
                    st.session_state[key_confirma_excluir] = False

                if not st.session_state[key_confirma_excluir]:
                    if col6.button("🗑️", key=key_cancelar):
                        st.session_state[key_confirma_excluir] = True
                else:
                    col6.markdown("Confirmar?")
                    col_e1, col_e2 = col6.columns(2)
                    if col_e1.button("✔️", key=f"sim_excluir_{row_id}"):
                        df = df.drop(index=row.name)
                        df.to_csv(ARQUIVO_CSV, index=False)
                        st.warning("❌ Atividade cancelada.")
                        st.session_state[key_confirma_excluir] = False
                        st.rerun()
                    if col_e2.button("✖️", key=f"nao_excluir_{row_id}"):
                        st.session_state[key_confirma_excluir] = False

                key_expandir_toggle = f"expandir_show_{row_id}"
                if col7.button("ℹ️", key=f"btn_expandir_{row_id}"):
                    st.session_state[key_expandir_toggle] = not st.session_state.get(key_expandir_toggle, False)

                if st.session_state.get(key_expandir_toggle, False):
                    with st.container():
                        with st.form(f"form_editar_{row_id}"):
                            operacao_nova = st.text_input("Operação", value=row['operacao'])
                            atividade_nova = st.text_input("Atividade", value=row['atividade'])
                            responsavel_novo = st.text_input("Responsável", value=row['responsavel'])
                            data_conclusao_nova = st.date_input("Data Conclusão", value=datetime.strptime(row['data_conclusao'], "%d/%m/%Y"))
                            reporgramacao_novo = st.text_input("Reprogramações", value=row['data_reprogramacao'])
                            prioridade_nova = st.selectbox("Prioridade", ["Alta", "Média", "Baixa"], index=["Alta", "Média", "Baixa"].index(row['prioridade']))
                            observacao_nova = st.text_area("Observações", value=row['observacao'])
                            col_form_btn1, col_form_btn2 = st.columns([1, 1])
                            submitted = col_form_btn1.form_submit_button("Salvar")
                            cancel_edit = col_form_btn2.form_submit_button("Cancelar")
                            if submitted:
                                df.at[row.name, 'operacao'] = operacao_nova
                                df.at[row.name, 'atividade'] = atividade_nova
                                df.at[row.name, 'responsavel'] = responsavel_novo
                                df.at[row.name, 'data_conclusao'] = data_conclusao_nova.strftime("%d/%m/%Y")
                                df.at[row.name, 'prioridade'] = prioridade_nova
                                df.at[row.name, 'observacao'] = observacao_nova
                                df.to_csv(ARQUIVO_CSV, index=False)
                                st.success("✏️ Atividade editada com sucesso!")
                                st.rerun()
                            if cancel_edit:
                                st.session_state[key_expandir_toggle] = False
                                st.rerun()

    st.divider()  

with col_dir:
    # === LISTAS SIMPLIFICADAS ===
    with st.container():
        st.markdown("### 🔁 Recorrentes")
        recorrentes = df[(df["classificacao"] == "Recorrente")]
        if status_filtro != "Todos":
            recorrentes = recorrentes[recorrentes["status"] == status_filtro]
        if not recorrentes.empty:
            col1, col2, col3, col4 = st.columns([1.1, 3, 1.8, 1.2])
            col1.markdown("**Operação**")
            col2.markdown("**Atividade**")
            col3.markdown("**Prazo**")
            col4.markdown("**Ações**")
            for _, row in recorrentes.iterrows():
                col1, col2, col3, col4, col5 = st.columns([1.1, 3, 1.8, 0.6, 0.6])
                col1.markdown(row["operacao"])
                col2.markdown(row["atividade"] if pd.notna(row["atividade"]) else "—")
                col3.markdown(row["data_conclusao"])

                # === Concluir com confirmação ===
                key_concluir_rec = f"concluir_rec_{row.name}"
                key_confirma_concluir_rec = f"confirmar_concluir_rec_{row.name}"

                if key_confirma_concluir_rec not in st.session_state:
                    st.session_state[key_confirma_concluir_rec] = False

                if not st.session_state[key_confirma_concluir_rec]:
                    if col4.button("✅", key=key_concluir_rec):
                        st.session_state[key_confirma_concluir_rec] = True
                else:
                    col4.markdown("Confirmar?")
                    col_c1, col_c2 = col4.columns(2)
                    if col_c1.button("✔️", key=f"sim_concluir_rec_{row.name}"):
                        concluir_recorrente(row.name)
                        st.session_state[key_confirma_concluir_rec] = False
                        st.rerun()
                    if col_c2.button("✖️", key=f"nao_concluir_rec_{row.name}"):
                        st.session_state[key_confirma_concluir_rec] = False

                # === Excluir com confirmação ===
                key_cancelar_rec = f"cancelar_rec_{row.name}"
                key_confirma_excluir_rec = f"confirmar_excluir_rec_{row.name}"

                if key_confirma_excluir_rec not in st.session_state:
                    st.session_state[key_confirma_excluir_rec] = False

                if not st.session_state[key_confirma_excluir_rec]:
                    if col5.button("🗑️", key=key_cancelar_rec):
                        st.session_state[key_confirma_excluir_rec] = True
                else:
                    col5.markdown("Confirmar?")
                    col_e1, col_e2 = col5.columns(2)
                    if col_e1.button("✔️", key=f"sim_excluir_rec_{row.name}"):
                        df = df.drop(index=row.name)
                        df.to_csv(ARQUIVO_CSV, index=False)
                        st.warning("❌ Atividade recorrente cancelada.")
                        st.session_state[key_confirma_excluir_rec] = False
                        st.rerun()
                    if col_e2.button("✖️", key=f"nao_excluir_rec_{row.name}"):
                        st.session_state[key_confirma_excluir_rec] = False

    st.divider()            
    st.markdown("### 📑 Acompanhamento")
    acompanhamento = df[(df["classificacao"] == "Acompanhamento")]
    if status_filtro != "Todos":
        acompanhamento = acompanhamento[acompanhamento["status"] == status_filtro]
    if not acompanhamento.empty:
        col1, col2, col3, col4 = st.columns([1.1, 3, 1.8, 1.2])
        col1.markdown("**Operação**")
        col2.markdown("**Atividade**")
        col3.markdown("**Prioridade**")
        col4.markdown("**Ações**")
        for _, row in acompanhamento.iterrows():
            col1, col2, col3, col4, col5 = st.columns([1.1, 3, 1.8, 0.6, 0.6])
            col1.markdown(row["operacao"])
            col2.markdown(row["atividade"] if pd.notna(row["atividade"]) else "—")
            col3.markdown(row["prioridade"])

            # === Concluir com confirmação ===
            key_concluir_acomp = f"concluir_acomp_{row.name}"
            key_confirma_concluir_acomp = f"confirmar_concluir_acomp_{row.name}"

            if key_confirma_concluir_acomp not in st.session_state:
                st.session_state[key_confirma_concluir_acomp] = False

            if not st.session_state[key_confirma_concluir_acomp]:
                if col4.button("✅", key=key_concluir_acomp):
                    st.session_state[key_confirma_concluir_acomp] = True
            else:
                col4.markdown("Confirmar?")
                col_c1, col_c2 = col4.columns(2)
                if col_c1.button("✔️", key=f"sim_concluir_acomp_{row.name}"):
                    df.at[row.name, "status"] = "Concluída"
                    df.to_csv(ARQUIVO_CSV, index=False)
                    st.session_state[key_confirma_concluir_acomp] = False
                    st.rerun()
                if col_c2.button("✖️", key=f"nao_concluir_acomp_{row.name}"):
                    st.session_state[key_confirma_concluir_acomp] = False

            # === Excluir com confirmação ===
            key_cancelar_acomp = f"cancelar_acomp_{row.name}"
            key_confirma_excluir_acomp = f"confirmar_excluir_acomp_{row.name}"

            if key_confirma_excluir_acomp not in st.session_state:
                st.session_state[key_confirma_excluir_acomp] = False

            if not st.session_state[key_confirma_excluir_acomp]:
                if col5.button("🗑️", key=key_cancelar_acomp):
                    st.session_state[key_confirma_excluir_acomp] = True
            else:
                col5.markdown("Confirmar?")
                col_e1, col_e2 = col5.columns(2)
                if col_e1.button("✔️", key=f"sim_excluir_acomp_{row.name}"):
                    df = df.drop(index=row.name)
                    df.to_csv(ARQUIVO_CSV, index=False)
                    st.warning("❌ Atividade de acompanhamento cancelada.")
                    st.session_state[key_confirma_excluir_acomp] = False
                    st.rerun()
                if col_e2.button("✖️", key=f"nao_excluir_acomp_{row.name}"):
                    st.session_state[key_confirma_excluir_acomp] = False

    st.markdown("---")            
    st.markdown("### 🗓️ Calendário")

    contagem_por_dia = (
        df_filtrado[df_filtrado["data_conclusao"].notna()]
        .groupby(["data_conclusao", "status"])
        .size()
        .reset_index(name="quantidade")
    )

    eventos_calendario = []
    for _, row in contagem_por_dia.iterrows():
        try:
            data = datetime.strptime(row["data_conclusao"], "%d/%m/%Y")
            eventos_calendario.append({
                "title": f"{row['status']}: {row['quantidade']}",
                "start": data.strftime("%Y-%m-%d"),
                "end": (data + timedelta(days=1)).strftime("%Y-%m-%d")
            })
        except Exception:
            continue

    calendar_options = {
        "initialView": "dayGridMonth",
        "editable": False,
        "locale": "pt-br",
        "height": 420,
        "eventDisplay": "block",
        "dayMaxEventRows": True,
        "dayMaxEvents": True,
        "eventTextColor": "#333333",
        "eventColor": "#cce5ff",
        "eventBackgroundColor": "#cce5ff",
        "eventBorderColor": "#99ccff",
        "eventFontSize": "10px"
    }

    calendar(events=eventos_calendario, options=calendar_options)

