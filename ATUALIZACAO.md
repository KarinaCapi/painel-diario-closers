# Painel Diário de Closers · rotina de atualização

Painel: `index.html` (estático) + `data.js` (dados). Só o `data.js` muda na rotina diária.
Senha de acesso da diretoria: a mesma dos outros painéis CapiHair (definida em `index.html`, `PWD_HASH`).

## Quando
Segunda a sexta, 11h (America/Sao_Paulo). D-1 = último dia de atendimento antes do dia da atualização (segunda-feira → sábado).

## Pendências
Relatório que faltar (dia útil sem relatório do closer) não aparece no painel: vai como lista de pendências no resumo da conversa de cada atualização.

## Fonte
Somente o grupo de WhatsApp **"Closeres"** (WhatsApp Web logado no Chrome da Karina). O relatório oficial do closer é a única fonte que confirma uma venda. Não usar planilha.

## Passo a passo
1. Abrir o grupo "Closeres" no WhatsApp Web (Claude in Chrome). Rolar para cima até a segunda-feira da **semana anterior** à semana do D-1, coletando cada mensagem pelo atributo `data-pre-plain-text` (ignorar os elementos internos cujo atributo é só `"* "`, que são itens de lista). Ler o texto via `get_page_text` em um `<article>` oculto injetado na página (o `javascript_tool` trunca saídas longas).
2. Para cada dia (seg–sáb) desde essa segunda até o D-1 e cada closer ativo, montar 1 registro:
   - `data` = data **do relatório** (não da mensagem: relatórios costumam chegar no dia seguinte). Se o closer corrigir a data depois (ex.: "pode editar e dia 11/12"), vale a correção.
   - `avP` = "Atendimento(s)" presencial; `avV` = "Vídeo(s)"; `vet` = vetados/desqualificados; `ind` = indicações; `trat` = tratamentos/renovações **fechados**.
   - `vendas` = 1 item por transplante fechado listado (`valor` em reais, `canal` "V" se a linha diz vídeo, senão "P", `origem` = nome entre parênteses = SDR/origem). Segundo transplante conta como venda. Tratamento, renovação, sessão avulsa, PRP, produto: **não** são venda (vão em `trat`).
   - Quando o cabeçalho traz um número de fechamentos ("Fechamento(s) (transplante): N"), **vale o cabeçalho** (decisão da Karina em 14/12/2026: a venda listada a mais na Luana em 08/12 não contou). Se a lista tiver mais vendas que o cabeçalho, conte só o número do cabeçalho (as primeiras da lista que são transplante) e cite o caso como dúvida no resumo. Só quando o campo está em branco vale a lista de nomes fechados. Registre a divergência em `obs`.
   - Sem relatório do closer naquele dia: `status:"pendente"` (sem números). Se o grupo disser que não trabalhou/atestado/folga: `status:"folga"`. Sábado é por escala: closer sem relatório no sábado recebe `status:"folga"` com `obs:"Sábado (escala): sem relatório"` (não é pendência).
   - Não colocar nome de paciente no arquivo (o repositório é público).
3. Montar `novos.json` = `{"data_referencia": D-1, "atualizado_em": agora ISO com -03:00, "registros": [...]}` com **todos** os registros dessa janela (semana anterior + semana atual) e rodar `python3 atualizar.py novos.json`. O script substitui os registros da janela, mantém o histórico, valida e só grava se não houver erro.
4. Conferência anti-contagem-dupla: a soma de vendas por dia impressa pelo script tem de bater com a soma das listas de fechados dos relatórios; reposts/citações de outras pessoas (Arnaldo, Vanessa, Karina citando o relatório) **não** são novos relatórios.
5. Publicar `data.js` no repositório `KarinaCapi/painel-diario-closers` (branch `main`) pela página de upload do GitHub no Chrome (`/upload/main`, `file_upload` com o arquivo em /home/claude; push por git a partir da nuvem é bloqueado) e validar em `https://karinacapi.github.io/painel-diario-closers/?v=<timestamp>` que `PAINEL_DATA.data_referencia` e `atualizado_em` mudaram.

## Closers ativos (unidade)
João Pedro e Assucena → Botafogo · Fabi → Barra · Luana (Luana Melo, número +55 62 9221-6439) → Goiânia.
A venda é do autor do relatório. Para um closer novo, adicionar em `closers` dentro do `data.js`.

## Metas e dias úteis (no `data.js`)
- `meta_diaria` por mês e filial (vendas por dia útil): nov/2026 Botafogo 3, Barra 1, Goiânia 2; dez/2026 Botafogo 4, Barra 1, Goiânia 1. Mês sem entrada usa o último mês definido: ao virar o mês, peça a meta nova à gestão.
- `feriados` (todas as filiais) e `feriados_filial` (só as filiais listadas): nov/2026 02/11 e 20/11; dez/2026 sem atendimento em 24, 25, 30 e 31/12; 23/12 Botafogo e Barra fechados.
- Por closer em Botafogo, a meta da filial é dividida entre os 2 closers. Venda paga no domingo conta na segunda-feira.
