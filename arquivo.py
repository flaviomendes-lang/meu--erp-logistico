import streamlit as st
import pandas as pd

# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA E BASE DE DADOS
# ==========================================
st.set_page_config(page_title="ERP Logístico Didático", page_icon="📦", layout="wide")

@st.cache_data # Isso faz o sistema não recriar os dados toda vez que o aluno clicar em algo
def carregar_dados():
    produtos_base = [
        'Cadeira', 'Mesa', 'Monitor', 'Teclado', 'Mouse', 'Gabinete', 'Placa Mãe', 'Memória RAM', 'SSD', 'Fonte'
    ] * 5
    
    materiais_data = {
        'ID_Prod': range(1, 51),
        'Produto': produtos_base,
        'Estoque_Atual': [10, 5, 20, 15, 30, 8, 12, 40, 25, 10] * 5,
        'Ponto_Pedido': [5, 5, 10, 5, 10, 3, 5, 15, 10, 5] * 5,
        'Componentes_BOM': [[f'Peca A-{i}', f'Peca B-{i}'] for i in range(1, 51)] 
    }
    
    frota_data = {
        'Placa': ['LOG-0001', 'TRP-9999', 'RAP-1234'],
        'Veiculo': ['Caminhão Baú', 'VUC', 'Fiorino'],
        'Capacidade_Kg': [12000, 4000, 650],
        'Status': ['Disponível', 'Em Rota', 'Disponível']
    }
    
    pedidos_data = {
        'ID_Pedido': [101, 102, 103, 104, 105, 106],
        'Cliente': ['Escola Alpha', 'Tech Store', 'Gamer Zone', 'Logistics SA', 'Home Office Cia', 'João Silva'],
        'Produto_Desejado': ['Mesa', 'Monitor', 'Cadeira', 'Monitor', 'Teclado', 'Mouse'],
        'Quantidade_Pedida': [10, 2, 15, 25, 5, 1],
        'Status_Pedido': ['Pendente'] * 6
    }
    
    return pd.DataFrame(materiais_data), pd.DataFrame(frota_data), pd.DataFrame(pedidos_data)

df_materiais, df_frota, df_pedidos = carregar_dados()

# ==========================================
# 2. INTERFACE E MENU LATERAL
# ==========================================
st.sidebar.title("Navegação do ERP")
st.sidebar.markdown("Escolha o módulo que deseja operar:")
modulo = st.sidebar.radio("", ["🏠 Início", "📦 WMS (Estoque)", "🤝 CRM (Pedidos)", "⚙️ MRP (Materiais)", "🏭 APS (Produção)", "🚚 TMS (Frota)"])

if modulo == "🏠 Início":
    st.title("🎯 Simulador ERP Logístico")
    st.write("Bem-vindo ao sistema de gestão integrada! Utilize o menu lateral para navegar entre os departamentos da empresa.")

elif modulo == "📦 WMS (Estoque)":
    st.title("📦 Módulo WMS - Gestão de Estoques")
    st.write("Visão geral do armazém. Veja o que precisa ser ressuprido!")
    df_view = df_materiais.copy()
    df_view['Status'] = df_view.apply(lambda x: '⚠️ Comprar' if x['Estoque_Atual'] <= x['Ponto_Pedido'] else '✅ OK', axis=1)
    st.dataframe(df_view, use_container_width=True)

elif modulo == "🤝 CRM (Pedidos)":
    st.title("🤝 Módulo CRM - Relacionamento com Clientes")
    st.write("Estes são os pedidos que acabaram de entrar no sistema:")
    st.dataframe(df_pedidos, use_container_width=True)

elif modulo == "⚙️ MRP (Materiais)":
    st.title("⚙️ Módulo MRP - Planejamento de Materiais")
    st.write("Avaliando se temos estoque para atender os clientes...")
    
    alertas = []
    for _, pedido in df_pedidos.iterrows():
        produto_info = df_materiais[df_materiais['Produto'] == pedido['Produto_Desejado']].iloc[0]
        saldo = produto_info['Estoque_Atual'] - pedido['Quantidade_Pedida']
        
        if saldo < 0:
            alertas.append({
                'Cliente': pedido['Cliente'],
                'Produto': produto_info['Produto'],
                'Falta_Produzir': abs(saldo),
                'Componentes_Para_Comprar': ", ".join(produto_info['Componentes_BOM'])
            })
    
    if alertas:
        st.error("🚨 ALERTA DE RUPTURA! Precisamos fabricar/comprar os seguintes materiais:")
        st.dataframe(pd.DataFrame(alertas), use_container_width=True)
    else:
        st.success("✅ Tudo certo! Temos estoque suficiente para todos os pedidos.")

elif modulo == "🏭 APS (Produção)":
    st.title("🏭 Módulo APS - Planejamento de Produção")
    st.write("Organizando a fila de separação/montagem no chão de fábrica (priorizando pedidos maiores):")
    ordem = df_pedidos.sort_values(by='Quantidade_Pedida', ascending=False).reset_index(drop=True)
    ordem['Prioridade_Fábrica'] = range(1, len(ordem) + 1)
    st.dataframe(ordem[['Prioridade_Fábrica', 'ID_Pedido', 'Cliente', 'Produto_Desejado', 'Quantidade_Pedida']], use_container_width=True)
    st.info("💡 **Reflexão para a equipe:** Por que priorizamos os pedidos maiores primeiro? Isso faz sentido na nossa operação atual?")

elif modulo == "🚚 TMS (Frota)":
    st.title("🚚 Módulo TMS - Gestão de Transportes")
    st.write("Frota disponível para expedir os pedidos de hoje:")
    st.dataframe(df_frota, use_container_width=True)
