# AGENTS.md

## Contexto e objetivo

Este repositório contém um dashboard acadêmico do PET-Saúde: Clima (GAT 2.2), voltado ao acesso à saúde mental em Porto Alegre antes, durante e depois das enchentes de 2024. O objetivo é transformar os dados públicos e agregados da Secretaria Municipal de Saúde (SMS/GERCON), consolidados pelo grupo, em visualizações interativas, transparentes e reproduzíveis para apoiar reuniões, análises e atividades de extensão.

O dashboard é uma análise acadêmica independente, não um painel oficial da Prefeitura. Não reproduza todo o Power BI municipal: priorize as perguntas de pesquisa do PET e os indicadores disponíveis na base consolidada.

## Stack e estrutura do projeto

- Python, Pandas e Streamlit.
- Priorize gráficos nativos do Streamlit (`st.line_chart`, `st.bar_chart`, `st.metric`, `st.dataframe`). Adicione bibliotecas externas apenas quando houver uma necessidade concreta e atualize o `requirements.txt`.
- A aplicação deve funcionar localmente e ser compatível com o Streamlit Community Cloud, com publicação a partir do GitHub.
- Não adicione banco de dados, backend separado, autenticação ou infraestrutura adicional sem necessidade e aprovação.

Estrutura inicial sugerida (adapte à estrutura existente, sem mover arquivos desnecessariamente):

```text
.
├── AGENTS.md
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── saude_mental.csv
```

Mantenha o projeto simples. Separe a leitura/validação dos dados e os cálculos em funções reutilizáveis. Crie módulos auxiliares e testes conforme o projeto crescer, evitando um único arquivo excessivamente grande.

## Base de dados

Use `saude_mental_dados.csv` como fonte consolidada inicial. Leia o arquivo em UTF-8, separado por vírgulas. Use caminhos relativos à raiz do projeto ou resolvidos a partir do arquivo da aplicação, nunca caminhos absolutos de um computador específico.

Cada linha representa uma combinação única de **ano, mês e categoria**. A versão inicial contém 72 registros, correspondentes a 36 meses de 2023 a 2025 e duas categorias (`Adulta` e `Infantil`). Uma linha existente não significa que todos os indicadores daquele mês foram preenchidos.

### Dicionário de dados

| Coluna | Tipo esperado | Significado |
|---|---|---|
| `ano` | inteiro | Ano de referência |
| `mes` | inteiro (1–12) | Mês de referência |
| `mes_nome` | texto | Nome do mês em português |
| `data` | data (YYYY-MM-DD) | Primeiro dia do mês de referência |
| `categoria` | texto | Adulta ou Infantil |
| `periodo` | texto | Antes, Durante ou Depois das enchentes |
| `janela_mensal` | texto | Jan–Abr, Mai–Jun ou Jul–Dez, independentemente do ano |
| `fila` | inteiro anulável | Estoque de solicitações em espera |
| `ofertas` | inteiro anulável | Ofertas de primeiras consultas no mês |
| `novas_solicitacoes` | inteiro anulável | Novas solicitações registradas no mês |
| `status_fila` | texto | Origem/tipo do valor de fila e situação de comparabilidade |
| `fonte_fila` | texto/URL | Referência do valor de fila |
| `fonte_fluxos` | texto/URL | Referência das ofertas e novas solicitações |
| `observacao` | texto | Notas sobre ausência de dados e limitações |

Os campos numéricos podem estar vazios. Preserve os valores originais; não preencha lacunas por interpolação, extrapolação ou estimativa sem uma análise separada, explicitamente identificada e aprovada. Não altere o CSV automaticamente durante a execução da aplicação.

### Qualidade e rastreabilidade

- Valide as colunas obrigatórias, a chave `(ano, mes, categoria)`, categorias válidas, datas coerentes e valores não negativos. Informe erros de leitura ou validação de forma clara.
- Converta indicadores para tipos numéricos anuláveis; preserve campos vazios como `NaN`/`NA`. Não use `fillna(0)` nos indicadores.
- Ordene a série pela data real, não pela ordem alfabética de `mes_nome`.
- Preserve `status_fila`, `fonte_fila`, `fonte_fluxos` e `observacao` durante o tratamento e a exportação.
- `nao_transcrito` significa ausência de valor conferido na base consolidada, não ausência de dados no sistema oficial. `grafico_historico` identifica valor transcrito de um gráfico; não o apresente como extração direta do painel. `linha_base_plano_comparabilidade_pendente` indica que a equivalência da definição precisa ser verificada. Exclua este último status das comparações padronizadas por padrão; ofereça inclusão explícita e sinalizada se útil.
- Na versão inicial, setembro/2024 não tem indicadores conferidos, janeiro/2024 não tem ofertas utilizáveis, 2025 está parcial e ofertas/novas solicitações de 2023 não constam na versão atual do documento. Não generalize a cobertura de uma métrica para outra.
- Ao incorporar novos dados, registre a fonte oficial, período, definição e eventual mudança de cobertura. Nunca invente valores para completar uma tabela.

## Metodologia de análise

### Períodos e comparabilidade

A classificação `periodo` do CSV é relativa à enchente de 2024:

- **Antes:** todo o ano de 2023 e janeiro–abril de 2024.
- **Durante:** maio–junho de 2024 (janela analítica de emergência e resposta imediata).
- **Depois:** julho–dezembro de 2024 e todo o ano de 2025.

Essas janelas são escolhas metodológicas do projeto, não datas oficiais de início ou término de todos os impactos. Para comparar fases **dentro de 2024**, filtre `ano == 2024` antes de agrupar por `periodo`. Para comparar os mesmos meses entre anos, utilize `janela_mensal` ou o número do mês, não `periodo`.

### Regras de cálculo

- **Fila:** é um estoque mensal de solicitações, não necessariamente pessoas únicas. Use média mensal, mediana ou estoque no mês selecionado. Nunca some a fila de meses diferentes como se fossem pessoas atendidas ou demandas únicas.
- **Ofertas:** primeiras consultas disponibilizadas, não consultas realizadas.
- **Novas solicitações:** fluxo de pedidos registrados no mês. Ofertas e novas solicitações podem ser somadas ao longo de períodos completos ou apresentadas como totais dos meses observados, com cobertura explícita.
- Calcule a média apenas sobre os meses com valor disponível para o indicador e categoria selecionados. Mostre sempre o número de meses observados e o esperado (por exemplo, 5/6).
- Para comparar anos, prefira os meses em comum com dados válidos para o mesmo indicador e categoria. Não compare uma média de poucos meses de 2025 com uma média anual de 2023/2024 como se fossem equivalentes.
- Para a opção de categorias combinadas, some as duas categorias dentro de cada mês apenas se ambas tiverem valor válido; depois calcule a média dos totais mensais. Em gráficos por categoria, mantenha as séries separadas. Não confunda soma de categorias com contagem de pessoas únicas.
- Variação percentual: `(valor_final - valor_inicial) / valor_inicial * 100`. Se o valor inicial estiver ausente ou for zero, não calcule uma variação percentual; exiba indisponibilidade.
- Não converta diferenças de fila e ofertas em atendimentos realizados, nem calcule saídas da fila por simples subtração sem dados que sustentem essa interpretação.
- Os dados são municipais e agregados. Não atribua causalidade às enchentes, não identifique indivíduos afetados e não faça inferências territoriais sem dados adicionais. Diferencie achados observados de hipóteses.

## Funcionalidades do dashboard

Priorize uma versão inicial funcional, com os seguintes componentes:

1. Visão geral com indicadores, cobertura dos dados e seleção do indicador.
2. Gráfico de barras das médias mensais antes, durante e depois das enchentes em 2024, com categorias separadas ou selecionáveis.
3. Gráfico de linhas da evolução mensal de 2023 a 2025, em ordem cronológica, destacando maio–junho de 2024 quando possível.
4. Comparação entre anos para meses equivalentes (por exemplo, abril de 2023, 2024 e 2025), com indicação de cobertura.
5. Comparação de ofertas e novas solicitações, sem confundir os dois indicadores com a fila.
6. Tabela interativa dos dados filtrados, opção de download em CSV e seção de fontes/metodologia.

Filtros principais: ano, categoria, indicador e mês/período. Permita selecionar média e mediana; disponibilize soma apenas para fluxos, não para a fila. Os filtros devem ser aplicados consistentemente e os títulos devem refletir o recorte efetivo. Uma comparação específica de 2024 pode ter filtro de ano fixo, desde que isso esteja explícito.

## Interface e experiência do usuário

- Use português do Brasil em toda a interface, rótulos, mensagens e documentação. Formate números para leitura em pt-BR, mas mantenha números puros na base de dados.
- Desenvolva uma interface limpa, responsiva e acessível, com layout que funcione em desktop e celular.
- Use cores consistentes e distinguíveis para as categorias; não dependa exclusivamente de cores para transmitir informação. Identifique os períodos e unidades nos gráficos.
- Evite escalas e agregações que produzam comparações enganosas. Não represente mês ausente como zero e não esconda lacunas na série. Não use linhas suavizadas que simulem observações inexistentes.
- Mostre avisos contextualizados para cobertura incompleta, filtros vazios e comparações indisponíveis. Não exiba métricas fictícias em estados sem dados.
- Preserve as fontes e notas metodológicas em uma seção visível, com links clicáveis. O usuário deve conseguir reproduzir a análise usando os dados filtrados.
- Prefira recursos nativos do Streamlit a CSS/HTML frágeis. Não use `unsafe_allow_html=True` com conteúdo não confiável.

## Convenções de desenvolvimento

- Use funções pequenas, nomes descritivos em `snake_case`, formatação consistente e type hints quando úteis. Siga a convenção de idioma do código existente.
- Evite duplicação de lógica de filtros e cálculos. Separe processamento de dados da renderização da interface quando apropriado.
- Use `st.cache_data` para leitura e transformações determinísticas, com estratégia de atualização coerente se a fonte mudar.
- Mantenha `requirements.txt` com apenas as dependências necessárias. Documente no README a instalação, execução, fontes, estrutura e limitações. Não invente versões de bibliotecas; fixe versões verificadas quando necessário para reprodutibilidade.
- Não faça mudanças fora do escopo solicitado, não introduza refatorações amplas sem necessidade e preserve alterações existentes dos colaboradores.
- Não sobrescreva arquivos de dados nem reordene/renomeie colunas da base sem justificativa. Se houver mudança de esquema, atualize os consumidores, documentação e validação juntos.

## Privacidade e publicação

- Utilize somente dados públicos e agregados autorizados para divulgação. Não inclua prontuários, identificadores de pacientes, microdados sensíveis, credenciais, tokens ou informações internas da SMS/PET.
- O repositório pode ser público para favorecer a reprodutibilidade, respeitando a autorização institucional e as condições de reutilização das fontes. Mantenha atribuição à Prefeitura/SMS/GERCON e identifique o produto como acadêmico independente.
- Não use nomes, marcas ou logotipos institucionais além do contexto do projeto sem alinhamento com o grupo e coordenação.
- Não inclua `.env`, `.streamlit/secrets.toml`, ambientes virtuais, caches ou arquivos temporários no Git. Caso sejam necessários segredos no futuro, utilize o mecanismo próprio da plataforma.

Fontes de referência:

- Portal da Transparência SMS: https://prefeitura.poa.br/sms/transparencia
- Portal de Dados Abertos GERCON: https://dadosabertos.poa.br/dataset/gercon-gerenciamento-de-consultas
- As referências específicas de cada registro constam nas colunas de fonte do CSV.

## Execução e verificação

```bash
python -m venv .venv
# Ative o ambiente virtual conforme seu sistema operacional.
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Antes de finalizar uma alteração:

- Verifique se o app inicia sem erros e se a leitura do CSV funciona com os caminhos do repositório.
- Teste os filtros individualmente, em combinação e sem seleção de dados.
- Confira os cálculos usando casos conhecidos: em abril/2024, fila adulta = 5723 e infantil = 4033; em maio/2024, adulta = 5554 e infantil = 3967. A oferta adulta de abril/2024 é 408 e a de maio é 304.
- Verifique que a média adulta de janeiro–abril/2024 é 6060,75 e que setembro ausente não entra como zero na média de julho–dezembro.
- Teste os casos de dados ausentes, períodos sem meses comparáveis, divisor zero e o status de comparabilidade pendente.
- Confira que a exportação contém o mesmo recorte selecionado e mantém a rastreabilidade.
- Execute testes automatizados existentes (por exemplo, `python -m pytest`, se configurado) e relate verificações realizadas ou impossibilitadas. Não afirme ter executado testes que não foram realizados.

## Critérios para concluir uma tarefa

Uma alteração deve entregar a funcionalidade pedida, preservar a integridade da base, respeitar a metodologia, funcionar com dados incompletos e manter a interface compreensível. Na resposta ao usuário, resuma as mudanças, arquivos afetados, verificações realizadas e limitações relevantes. Em caso de dúvida metodológica, prefira expor a limitação a produzir resultados aparentemente completos, mas não sustentados pelos dados.
