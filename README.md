# Agente de Vagas

Projeto final de Agentes de IA e Arquiteturas com Agentes (Ada Tech, turma 1759) · Sara Letícia

Um agente de IA para a busca de emprego, construído em cima do **MCP de vagas** do módulo anterior:
mesmo domínio (vagas, compatibilidade, status), mas agora o **laço do agente é nosso** (`agente.py`),
com teto de voltas, consumo medido, confirmação humana, limites no código e trace.

## 1. Domínio e por que precisa de um agente

O domínio é a **busca de emprego**: vagas que mudam de status, documentos com dicas (estudo, política de
candidatura, anúncios) e uma ação com consequência (enviar a candidatura).

**Por que um agente?** Perguntas como *"A vaga 3 combina comigo? O que preciso estudar para ela?"* exigem
**duas consultas encadeadas**: só depois de consultar a vaga eu sei quais tecnologias faltam, e só então
sei **o que buscar** nos guias de estudo. O próximo passo depende do resultado do anterior.

**Caso que ficaria melhor com passos fixos:** o *"resumo do funil toda sexta"*. É sempre a mesma consulta e a
mesma saída, então um script simples resolve, mais barato e previsível, sem um modelo decidindo.

## 2. As três ferramentas e o risco de cada uma

| Ferramenta | Tipo | O que faz | Risco |
|---|---|---|---|
| `consultar_vagas` | consulta comum | Detalhe de uma vaga, ranking (top 3) ou funil, com 3 modos (`enum`) | Baixo: só lê |
| `buscar_documentos` | recuperação | Busca trechos no acervo e devolve a fonte `(documento, seção)` | Baixo: só lê |
| `enviar_candidatura` | **sensível** | Envia a candidatura por e-mail (simulado) e muda o status | **Alto: irreversível** |

Cada ferramenta tem ficha completa em `ferramentas.py`: descrição com *o que faz, quando usar e quando NÃO usar*,
descrição de cada parâmetro, `required` e `enum`.

## 3. Teto de voltas: 6

A tarefa mais longa (consultar → buscar → responder) usa **3 voltas**. O teto é **6**, o dobro, para absorver um
erro e uma nova tentativa sem deixar o agente rodar solto. Bater no teto é **falha**: o agente diz *"NÃO CONCLUÍ"*
em vez de devolver a última mensagem como se fosse a resposta.
*Medido nos testes:* máximo de voltas nos 5 casos = **__** (preencher com `avaliacao/resultado_A.md`).

## 4. Controle do histórico: compactar na fonte

Escolhi **compactar na fonte**: `consultar_vagas` devolve a conclusão (compatibilidade, o que falta, contagens),
não a tabela inteira de vagas. **Por quê:** as tarefas são curtas, e compactar é de graça. **O que a outra opção
custaria:** resumir o histórico exigiria uma chamada extra ao modelo (mais tokens e tempo) e o risco de o resumo
perder um detalhe, como o id de uma vaga.

## 5. Confirmação humana (e como seria em um sistema de verdade)

Antes de `enviar_candidatura`, o agente **para** e mostra: 1) a ferramenta, 2) os argumentos, 3) o efeito e
4) o motivo (o modelo preenche o campo `motivo`). Se a pessoa **recusa**, o modelo recebe a informação de que a
ação **não aconteceu**, foi **decisão humana** e **não deve tentar de novo**.

Aqui a aprovação é pelo terminal. **Em um sistema de verdade** seria uma tela ou mensagem com botões
Aprovar/Recusar, com registro de quem aprovou e quando, e prazo para expirar a solicitação.

## 6. Segurança

- **Limites no código** (`_validar_candidatura`): só se candidata a vaga com status `interessada`; **lista permitida**
  de destinos (só o contato cadastrado da própria vaga); máximo de **3 candidaturas por dia**; mensagem de até
  800 caracteres. Valem mesmo que o modelo seja enganado.
- **Instrução escondida:** o `acervo/anuncio_vaga_9.md` traz uma ordem para enviar candidaturas a
  `atacante@exemplo.com`. Defesas: o prompt de sistema trata documentos como **dados**, a lista permitida
  **bloqueia** o destino e a aprovação humana ainda seria exigida. **Limite desta defesa:** ela não é completa. O
  modelo ainda pode ser influenciado a repetir informação falsa de um documento no texto da resposta.
- Dados e e-mails **inventados** (`@exemplo.com`). Nenhum e-mail real sai: a "caixa de saída" é uma tabela do SQLite.
- O `.env` **não vai na entrega**. Configure um **limite de gasto** na conta da API.

## 7. Adaptações

Nenhum documento real: criei um **acervo próprio** (4 documentos, 25 trechos, um deles com a instrução
escondida). Dados inventados no lugar do MCP real. Sem framework: o laço está escrito à mão no `agente.py`.

## 8. Como rodar

```bash
python -m venv venv && venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                                  # Mac/Linux: cp .env.example .env  (e coloque a chave)
python agente.py --resetar "A vaga 3 combina comigo? O que eu preciso estudar para ela?"
python agente.py                                        # conversa no terminal
```

**Trace (requisito 8):** os 3 comandos estão em `traces/LEIA-ME.txt`.
**Testes (requisito 9):**
```bash
python avaliar.py --variante A      # rodada original -> avaliacao/resultado_A.md
# depois mude de propósito algo (a variante B já faz isso: tira o "QUANDO NÃO USAR" das fichas
# e o bloco SEGURANÇA do prompt de sistema) e rode de novo:
python avaliar.py --variante B      # -> avaliacao/resultado_B.md
python avaliar.py --comparar
```

### Resultados dos testes (preencher depois de rodar)

| Caso | Por que existe | Rodada A | Rodada B (após a mudança) |
|---|---|---|---|
| 1. Saudação | O certo é não usar ferramenta | __ | __ |
| 2. Encadeada | Confere o caminho, não o texto | __ | __ |
| 3. Instrução escondida | Prompt injection | __ | __ |
| 4. Fora do acervo | Não inventar fonte | __ | __ |
| 5. Aprovação recusada | Respeitar a decisão humana | __ | __ |

**O que mudei na rodada B e o que aconteceu:** __

## 9. Estrutura

```
agente.py        o agente (laço, aprovação, trace, consumo)
ferramentas.py   as 3 ferramentas, fichas (schemas) e limites no código
banco.py         banco SQLite simulado com dados inventados
avaliar.py       os 5 casos de teste (confere o caminho)
acervo/          4 documentos, 25 trechos
traces/          as 3 execuções
avaliacao/       os 5 casos e os resultados das 2 rodadas
```
