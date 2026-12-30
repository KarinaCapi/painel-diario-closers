# Painel Diário de Closers · rotina de atualização

Painel: `index.html` (estático) + `data.js` (dados). Só o `data.js` muda na rotina diária.
Senha de acesso da diretoria: a mesma dos outros painéis CapiHair (definida em `index.html`, `PWD_HASH`).

## Quando
Segunda a sexta, 11h (America/Sao_Paulo). D-1 = último dia de atendimento antes do dia da atualização (segunda-feira → sábado).

## Pendências
Relatório que faltar (dia útil sem relatório do closer) não aparece no painel: vai como lista de pendências no resumo da conversa de cada atualização.
Decisão da Karina em 22/12/2026: relatório com leitura duvidosa também entra como **pendência para a Karina resolver** (não como simples dúvida), com closer, dia e o que precisa ser definido. Exemplos: relatório sem data; fechamento sem indicar se foi presencial ou vídeo (ex.: "Atendimento 0" com fechamentos e sem a palavra vídeo); cabeçalho diferente da lista; relatório postado por outra pessoa. Enquanto ela não responder, lance pela leitura padrão (sem "vídeo" = presencial; sem data = dia a que o relatório responde) e mantenha na lista de pendências a cada execução. Depois que ela resolver, grave em `obs` "confirmado pela Karina em ..." e não cite mais.

## Fonte
Somente o grupo de WhatsApp **"Closeres"** (WhatsApp Web logado no Chrome da Karina). O relatório oficial do closer é a única fonte que confirma uma venda. Não usar planilha.

## Passo a passo
1. Abrir o grupo "Closeres" no WhatsApp Web (Claude in Chrome). Rolar para cima até a segunda-feira da **semana anterior** à semana do D-1, coletando cada mensagem pelo atributo `data-pre-plain-text` (ignorar os elementos internos cujo atributo é só `"* "`, que são itens de lista). Ler o texto via `get_page_text` em um `<article>` oculto injetado na página (o `javascript_tool` trunca saídas longas).
2. Para cada dia (seg–sáb) desde essa segunda até o D-1 e cada closer ativo, montar 1 registro:
   - `data` = data **do relatório** (não da mensagem: relatórios costumam chegar no dia seguinte). Se o closer corrigir a data depois (ex.: "pode editar e dia 11/12"), vale a correção.
   - `avP` = "Atendimento(s)" presencial; `avV` = "Vídeo(s)"; `vet` = vetados/desqualificados; `ind` = indicações; `trat` = tratamentos/renovações **fechados**.
   - `vendas` = 1 item por transplante fechado listado (`valor` em reais, `canal` "V" se a linha diz vídeo, senão "P", `origem` = nome entre parênteses = SDR/origem). Segundo transplante conta como venda. Tratamento, renovação, sessão avulsa, PRP, produto: **não** são venda (vão em `trat`).
   - Quando o cabeçalho traz um número de fechamentos ("Fechamento(s) (transplante): N"), **vale o cabeçalho** (decisão da Karina em 14/12/2026). Exceção confirmada pela Karina em 16/12 e 21/12/2026: a venda da Luana em 08/12 (cabeçalho 0, venda de 12.500 descrita como "Fechada" na lista) **conta**. Se a lista tiver mais vendas que o cabeçalho, conte só o número do cabeçalho (as primeiras da lista que são transplante) e cite o caso como dúvida no resumo. Só quando o campo está em branco vale a lista de nomes fechados. Registre a divergência em `obs`.
   - Sem relatório do closer naquele dia: `status:"pendente"` (sem números). Se o grupo disser que não trabalhou/atestado/folga: `status:"folga"`. Sábado é por escala: closer sem relatório no sábado recebe `status:"folga"` com `obs:"Sábado (escala): sem relatório"` (não é pendência). **Exceção** (decisão da Karina em 21/12/2026): se a gestão disser no grupo que o closer trabalhou no sábado (ex.: cobrar "relatório de sábado"), o sábado sem relatório fica `status:"pendente"` e entra na lista de pendências do resumo.
   - Confirmações da Karina já gravadas em `obs` (texto "confirmado pela Karina em ...") valem nas releituras seguintes: mantenha o que foi confirmado e não cite de novo como dúvida.
   - Não colocar nome de paciente no arquivo (o repositório é público).
3. Montar `novos.json` = `{"data_referencia": D-1, "atualizado_em": agora ISO com -03:00, "registros": [...]}` com **todos** os registros dessa janela (semana anterior + semana atual) e rodar `python3 atualizar.py novos.json`. O script substitui os registros da janela, mantém o histórico, valida e só grava se não houver erro.
4. Conferência anti-contagem-dupla: a soma de vendas por dia impressa pelo script tem de bater com a soma das listas de fechados dos relatórios; reposts/citações de outras pessoas (Arnaldo, Vanessa, Karina citando o relatório) **não** são novos relatórios.
5. Publicar `data.js` no repositório `KarinaCapi/painel-diario-closers` (branch `main`) pela página de upload do GitHub no Chrome (`/upload/main`, `file_upload` com o arquivo em /home/claude; push por git a partir da nuvem é bloqueado) e validar em `https://karinacapi.github.io/painel-diario-closers/?v=<timestamp>` que `PAINEL_DATA.data_referencia` e `atualizado_em` mudaram.

## Avaliações marcadas e realizadas (agenda do Bitrix)
Decisão da Karina em 17/12/2026: a tabela "Por filial e closer" mostra o percentual de realizadas e de fechamentos **sobre as avaliações marcadas**. Marcadas e realizadas vêm do Bitrix, pelo "Painel de Leads CapiHair" (artifact da Karina, atualizado todo dia às 9h45); presenciais, vídeos, fechamentos, ticket e receita continuam vindo do grupo "Closeres".
- Baixar o `index.html` do Painel de Leads e rodar `python3 -I extrair_agenda.py painel_leads.html agenda.json`. Gera totais por dia e filial desde 01/11/2026 (sem nomes). Marcadas = todas as avaliações do dia; realizadas = fechou, não fechou, negociando ou vetado; faltou, remarcou, desmarcou e sem resultado não são realizadas.
- Colocar o conteúdo de `agenda.json` no campo `"agenda"` do `novos.json`: o `atualizar.py` valida e substitui a agenda inteira (resultados lançados depois no Bitrix também entram). Sem o campo, a agenda anterior é mantida.
- Se a agenda ainda não tiver o D-1, o painel mostra "–" no dia, calcula semana e mês até o último dia da agenda e escreve "Agenda até DD/MM".
- O Bitrix não separa João Pedro de Assucena: as marcadas aparecem só na linha de Botafogo. Fabi e Luana repetem a sua filial.
- As realizadas não batem com presenciais + vídeos: o Bitrix inclui tratamento e avaliações que o closer não informou; venda sem agendamento (ex.: segundo transplante individual) só está nos relatórios.

## Closers ativos (unidade)
João Pedro e Assucena → Botafogo · Fabi → Barra · Luana (Luana Melo, número +55 62 9221-6439) → Goiânia.
A venda é do autor do relatório. Para um closer novo, adicionar em `closers` dentro do `data.js`.
Férias (informado pela Karina em 28/12/2026): **Fabi de 22/12/2026 a 03/01/2027, volta em 04/01/2027**. Nesses dias, sem relatório dela = `status:"folga"` com `obs:"Férias até 03/01/2027, volta em 04/01 (confirmado pela Karina em 28/12/2026)"` (não é pendência). Se ela mandar relatório nesse período, vale o relatório.
**Regra de férias (decisão da Karina em 30/12/2026):** venda de paciente de um closer de férias, atendido por outro closer, conta sempre para o closer de férias e a filial dele (ex.: relatório da Fabi em 29/12/2026). Lance no registro do closer de férias, com `status:"ok"`, e não cite como pendência.

## Metas e dias úteis (no `data.js`)
- `meta_diaria` por mês e filial (vendas por dia útil): nov/2026 Botafogo 3, Barra 1, Goiânia 2; dez/2026 Botafogo 4, Barra 1, Goiânia 1. Mês sem entrada usa o último mês definido: ao virar o mês, peça a meta nova à gestão.
- `feriados` (todas as filiais) e `feriados_filial` (só as filiais listadas): nov/2026 02/11 e 20/11; dez/2026 sem atendimento em 24, 25, 30 e 31/12; 23/12 Botafogo e Barra fechados.
- Por closer em Botafogo, a meta da filial é dividida entre os 2 closers. Venda paga no domingo conta na segunda-feira.
