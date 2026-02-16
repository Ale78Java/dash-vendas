import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import altair as alt
from PIL import Image
import openpyxl  

# criando o layout da pagina 
st.set_page_config(
    page_title='Dash Vendas',
    page_icon='$',
    layout='wide',
    initial_sidebar_state='expanded'
)

# carregando o dataframe 
df_vendas = pd.read_excel('./system_extraction.xlsx')
df_vendas['Data'] = pd.to_datetime(df_vendas['Data'].dt.date)
#df_vendas

# criando o sidebar 
with st.sidebar:
    st.subheader('Menu de seleção')

    logo = Image.open('./img_vendas.jpg')
    st.image(logo)

    fregiao = st.selectbox('Selecione a região', df_vendas['Região'].unique())
    fvendedor = st.selectbox('Selecione o vendendor', df_vendas[(df_vendas['Região']==fregiao)]['Vendedor'].unique())
    fdata = st.date_input('Selecione a data', df_vendas['Data'].max())

# tabelas de apoio 
# tabelas de localização
tabloc1 = df_vendas.loc[(df_vendas['Data'].dt.date==fdata)]
#tabloc1

# tabelas de agrupamento 
tabgrupmes = df_vendas.groupby(df_vendas['Data'].dt.month)['Valor Pedido'].sum().reset_index()
#tabgrupmes
tabgrupmes_qnt = df_vendas.groupby(df_vendas['Data'].dt.month)['Quantidade'].sum().reset_index()
#tabgrupmes_qnt


#graficos 
# variaveis de apoio 
largura = 400
altura = 300

# graficos por dia 
graf1 = alt.Chart(tabloc1).mark_bar(
).encode(
    x= 'Vendedor',
    y= alt.Y('sum(Valor Pedido):Q'),
    color= alt.Color('Vendedor:N')
).properties(
    title = 'Vendas por vendedor',
    width = largura,
    height = altura
)

graf2 = alt.Chart(tabloc1).mark_bar(
).encode(
    x='Vendedor',
    y = alt.Y('sum(Quantidade)'),
    color=alt.Color('Vendedor')
).properties(
    title = 'Quantidade de vendas por vendedor',
    width = largura,
    height = altura
)
graf3 = alt.Chart(tabgrupmes).mark_line(
    color='burlywood',
    point=True 
).encode(
    x= 'Data',
    y='Valor Pedido',
).properties(
    title = 'Evolução de vendas por mês',
    width = largura,
    height = altura
)
graf4 = alt.Chart(tabgrupmes_qnt).mark_line(
    color='cadetblue',
    point = True
).encode(
    x='Data',
    y='Quantidade'
).properties(
    title = 'Evolução de quantidades vendidas no mês',
    width = largura,
    height = altura
)


# Criando o menu de navegação
menu_navegacao = option_menu('Menu', ['Resultado Geral', 'Regiões', 'Vendedores'],
                             icons=['bar-chart','bar-chart','bar-chart'],
                             menu_icon='bar-chart',
                             default_index=0,
                             orientation='horizontal')
if menu_navegacao == 'Resultado Geral':
# posicionando os itens na pagina 
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader('Resumo do dia')
        opcao = st.radio('Selecione a opção de visualização', ('Valores','Quantidades'), horizontal= True)
        if opcao == 'Valores':
            st.metric(f'Valor de vendas em {fdata}', f'R$ {tabloc1['Valor Pedido'].sum():,.2f} ')
            st.altair_chart(graf1)
        else:
            st.metric(f'Total de vendas em {fdata}', tabloc1['Quantidade'].sum())
            st.altair_chart(graf2)
    
    with col2:
        st.subheader('desempenho no ano')
        opcao_mes = st.radio('Selecione a visualização dos gráficos', ('Valores','Quantidades'))
        if opcao_mes == 'Valores':
            st.altair_chart(graf3)
        else:
            st.altair_chart(graf4)
        
    with col3:
        st.subheader('ranking')
        opcao_ranking = st.radio('Selecione a visualização do ranking', ('Regional', 'Vendedor', 'Produto'), horizontal = True)
        if opcao_ranking == 'Regional':
            with st.expander('Ranking de regiões'):
                st.text('Ranking por valor de vendas vendas')
                tab_ranking_regional = df_vendas.groupby('Região',)['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=False)
                tab_ranking_regional['Valor'] = tab_ranking_regional['Valor Pedido'].map('R$ {:,.2f}'.format)
                tab_ranking_regional = tab_ranking_regional.drop(columns=['Valor Pedido'])
                tab_ranking_regional

                tab_ranking_regional_qnt = df_vendas.groupby('Região')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=False)
                tab_ranking_regional_qnt
        elif opcao_ranking == 'Vendedor':
            with st.expander('Ranking por vendedor'):
                st.text('Ranking por Vendedor')
                tab_ranking_vendedor = df_vendas.groupby('Vendedor')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=False)
                tab_ranking_vendedor['Valor vendas'] = tab_ranking_vendedor['Valor Pedido'].map('R$ {:,.2f}'.format)
                tab_ranking_vendedor = tab_ranking_vendedor.drop(columns=['Valor Pedido'])
                tab_ranking_vendedor
                
                tab_ranking_vendedor_qnt = df_vendas.groupby('Vendedor')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=False)
                tab_ranking_vendedor_qnt
        else:
            with st.expander('Ranking por produto'):
                tab_ranking_produto = df_vendas.groupby('Produto vendido')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=False)
                tab_ranking_produto['Valor'] = tab_ranking_produto['Valor Pedido'].map('R$ {:,.2f}'.format)
                tab_ranking_produto = tab_ranking_produto.drop(columns=['Valor Pedido'])
                tab_ranking_produto

                tab_ranking_produto_qnt = df_vendas.groupby('Produto vendido')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=False)
                tab_ranking_produto_qnt

elif menu_navegacao == 'Regiões':
   #tabelas de localização 
   tab_data_reg = df_vendas.loc[(df_vendas['Data'].dt.date==fdata) &
                                 (df_vendas['Região']==fregiao)]
   #tab_data_reg
   
   tab_loc_reg = df_vendas.loc[(df_vendas['Região']==fregiao)]

   # Tabelas de agrupamento 
   tab_valor_vendas = tab_data_reg.groupby('Vendedor')['Valor Pedido'].sum().reset_index()
   #tab_valor_vendas
   tab_qnt_vendas = tab_data_reg.groupby('Vendedor')['Quantidade'].sum().reset_index()
   #tab_qnt_vendas
   tab_evol_vendas_mes = tab_loc_reg.groupby(tab_loc_reg['Data'].dt.month)['Valor Pedido'].sum().reset_index()   
   tab_evol_qnt_mes = tab_loc_reg.groupby(tab_loc_reg['Data'].dt.month)['Quantidade'].sum().reset_index()

   # graficos 
   graf_valor_venda_reg = alt.Chart(tab_valor_vendas).mark_bar(
   ).encode(
       x= 'Vendedor',
       y='Valor Pedido',
       color=alt.Color('Vendedor:N')
   ).properties(
       title = f'Vendoas por vendedor da {fregiao}',
       width = largura,
       height = largura
   )

   graf_qnt_vendas_reg = alt.Chart(tab_qnt_vendas).mark_bar(
   ).encode(
       x='Vendedor',
       y='Quantidade',
       color=alt.Color('Vendedor:N')
   ).properties(
       title = f'Quantidade vendida na região {fregiao}',
       width = largura,
       height = altura
   )
   graf_evol_vendas_vlr_reg = alt.Chart(tab_evol_vendas_mes).mark_line(
       color='forestgreen',
       point=True
   ).encode(
    x='Data',
    y='Valor Pedido'
   ).properties(
    title= f'Evolução valor de vendas da região {fregiao}',
    width = largura,
    height = altura
   )

   graf_evol_qnt_reg = alt.Chart(tab_evol_qnt_mes).mark_line(
       color='fuchsia',
       point = True
   ).encode(
       x='Data',
       y='Quantidade'
   ).properties(
       title = 'Evolução quantidade vendida no ano',
       width = largura,
       height = altura
   )

   reg1, reg2, reg3 = st.columns(3)
   with reg1:
       st.subheader('Resumo do dia')
       opcao_mes_reg = st.radio('Selecione a visualização', ('Valor Vendas', 'Quantidade'), horizontal=True)
       if opcao_mes_reg == 'Valor Vendas':
           st.metric(f'Valor vendido da regional {fregiao} em {fdata}', f' R$ {tab_data_reg['Valor Pedido'].sum():,.2f}')
           st.altair_chart(graf_valor_venda_reg)
       else:
            st.metric(f'Valor vendido da regional {fregiao} em {fdata}', tab_data_reg['Quantidade'].sum())
            st.altair_chart(graf_qnt_vendas_reg)
   with reg2:
       st.subheader('Desempenho ano')
       opcao_reg2 = st.radio('Selecione o tipo de grásfico', ('Valor das Vendas', 'Quantidade vendida'), horizontal=True)
       if opcao_reg2 == 'Valor das Vendas':
           st.altair_chart(graf_evol_vendas_vlr_reg)
       else:
           st.altair_chart(graf_evol_qnt_reg)
   with reg3:
       st.subheader('Indicadores Regional')
       opcao_ramnkin_reg = st.radio('Selecione a visualização',('Vendedor','Produto'), horizontal =True)
       if opcao_ramnkin_reg == 'Vendedor':
           with st.expander(f'Ranking Vendedor da região {fregiao}'):
               tab_ranking_vendedor_reg = tab_loc_reg.groupby('Vendedor')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=True)
               tab_ranking_vendedor_reg['Valor'] = tab_ranking_vendedor_reg['Valor Pedido'].map(' R$ {:,.2f}'.format)
               tab_ranking_vendedor_reg = tab_ranking_vendedor_reg.drop(columns=['Valor Pedido'])
               tab_ranking_vendedor_reg

               tab_ranking_vendedor_reg_qnt = tab_loc_reg.groupby('Vendedor')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=True)
               tab_ranking_vendedor_reg_qnt
       else:
           with st.expander(f'Ranking produtos vendidos da região {fregiao}'):
               tab_ranking_produtos_reg = tab_loc_reg.groupby('Produto vendido')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=True)
               tab_ranking_produtos_reg['Valor'] = tab_ranking_produtos_reg['Valor Pedido'].map('R$ {:,.2f}'.format)
               tab_ranking_produtos_reg = tab_ranking_produtos_reg.drop(columns=['Valor Pedido'])
               tab_ranking_produtos_reg

               tab_ranking_produtos_reg_qnt = tab_loc_reg.groupby('Produto vendido')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=True)
               tab_ranking_produtos_reg_qnt


else:
    
    # tabelas de apoio 
    tab_loc_vendedor = df_vendas.loc[(df_vendas['Vendedor']==fvendedor)&
                                     (df_vendas['Data'].dt.date==fdata)]
    
    tab_loc_vendedor2 = df_vendas.loc[(df_vendas['Vendedor']==fvendedor)]

    tab_agrupa_vendedor = df_vendas.loc[(df_vendas['Vendedor']==fvendedor)]
    tab_agrupa_vendedor = tab_agrupa_vendedor.groupby(tab_agrupa_vendedor['Data'].dt.month)['Valor Pedido'].sum().reset_index()

    tab_agrupa_vendedor_qnt = df_vendas.loc[(df_vendas['Vendedor']==fvendedor)]
    tab_agrupa_vendedor_qnt = tab_agrupa_vendedor_qnt.groupby(tab_agrupa_vendedor_qnt['Data'].dt.month)['Quantidade'].sum().reset_index()
    
    # graficos dos vendedores 
    graf_vend1 = alt.Chart(tab_agrupa_vendedor).mark_line(
       color='mediumseagreen',
       point=True
    ).encode(
        x='Data',
        y='Valor Pedido'
    ).properties(
        title = f'Evolução das vendas de {fvendedor}',
        width = largura,
        height = altura
    )

    graf_vend2 = alt.Chart(tab_agrupa_vendedor_qnt).mark_line(
        color='beige',
        point=True
    ).encode(
        x= 'Data',
        y='Quantidade'
    ).properties(
        title = f'Quantidade vendida de {fvendedor}',
        width = largura,
        height = altura
    )
    
    # organinando os componentes da pagina 
    vend1, vend2, vend3 = st.columns(3)
    with vend1:
        st.subheader('Resumo do dia')
        opcao_vend1 = st.radio('Selecione a visualização', ('Valor', 'Quantidade'), horizontal=True)
        if opcao_vend1 == 'Valor':
         st.metric(f'Valor vendido em {fdata}', f'R$ {tab_loc_vendedor['Valor Pedido'].sum():,.2f}')
         
        else:
         st.metric(f'Quantidade vendida em {fdata}', tab_loc_vendedor['Quantidade'].sum())
    with vend2:
        st.subheader('Desempenho no ano')
        opcao_vend2 = st.radio('Selecione uma opção de visualização', ('Valor', 'Quantidade'), horizontal=True)
        if opcao_vend2 == 'Valor':
            st.altair_chart(graf_vend1)
        else:
            st.altair_chart(graf_vend2)

    with vend3:
        st.subheader('Rankings e indicadores')
        opcao_vend3 = st.radio('Selecione a visualização', ('Região', 'Produto'), horizontal=True)
        if opcao_vend3 == 'Região':
         with st.expander('Ranking Vendedor por região'):
             tab_ranking_vend_reg = tab_loc_vendedor2.groupby('Região')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending=False)
             tab_ranking_vend_reg['Valor'] = tab_ranking_vend_reg['Valor Pedido'].map('R$ {:,.2f}'.format)
             tab_ranking_vend_reg = tab_ranking_vend_reg.drop(columns=['Valor Pedido'])
             tab_ranking_vend_reg

             tab_ranking_vend_reg_qnt = tab_loc_vendedor2.groupby('Região')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending=False)
             tab_ranking_vend_reg_qnt
        
        else:
         with st.expander('Ranking de vendedor por produto'):
             tab_ranking_vend_produto = tab_loc_vendedor2.groupby('Produto vendido')['Valor Pedido'].sum().reset_index().sort_values('Valor Pedido', ascending = False)
             tab_ranking_vend_produto['Valor'] = tab_ranking_vend_produto['Valor Pedido'].map('R$ {:,.2f}'.format)
             tab_ranking_vend_produto = tab_ranking_vend_produto.drop(columns=['Valor Pedido'])
             tab_ranking_vend_produto

             tab_ranking_vend_produto_qnt = tab_loc_vendedor2.groupby('Produto vendido')['Quantidade'].sum().reset_index().sort_values('Quantidade', ascending = False)
             tab_ranking_vend_produto_qnt

        
    
            

        

    
               

