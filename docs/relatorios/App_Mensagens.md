# App de retenção e mensagem com IA

O app mostra, para cada assinante, a chance de sair em 60 dias, os motivos, a decisão de contato e a mensagem. Quem opera não precisa saber programar.

## Como abrir

Na raiz do projeto, com o ambiente ativado e as dependências instaladas:

```
python -m marimo run src/app/app.py
```

O app abre sem chave e sem os dados brutos. A chave (`ANTHROPIC_API_KEY`, no arquivo `.env`, que fica fora do Git) só é necessária para gerar mensagens novas com a IA.

## O que acontece na tela

**Aba Assinantes**

1. **Lista:** pessoas da amostra, do maior para o menor risco, com filtros de decisão e risco.
2. **Decisão:** o que fazer, com qual oferta e por quê. Vem da regra em `src/modelo/regra_contato.json`.
3. **Risco e motivos:** o modelo roda na hora. Junto do score aparece quantas pessoas parecidas saíram no teste.
4. **Simulação:** mudar treinos, uso do app, renovação ou cobrança refaz o risco e a decisão. Mostra associação, não causa.
5. **Mensagem:** aparece como o cliente veria. O texto pode ser editado, e a conferência acompanha a digitação. O app não envia nada.

**Aba Plano do mês:** contatos, custo e saídas esperadas na base inteira.

## Desenho da tela

- A decisão vem primeiro; simulador, edição e dados enviados à IA ficam recolhidos até serem necessários.
- Uma cor de destaque. O nível de risco sempre tem ícone e texto, além da cor.
- Contraste dos textos acima de 4,5:1 nos temas claro e escuro. No celular, a lista fica acima do detalhe.
- Para trocar as cores, basta mudar as variáveis no início de `src/app/estilo.css`.

## Mensagem com IA

| Item | Definição |
|---|---|
| Modelo | Claude Haiku 5.5 |
| Briefing | `src/app/briefing.json`, com os sete campos da Aula 9. **Rascunho: aguarda validação de Negócios** |
| Muda a cada pessoa | Persona, faixa de risco, plano, uso, objetivo declarado, oferta e canal |
| Não é enviado | Nome, e-mail, ID, idade, score exato e contagem exata de treinos |
| Conferência | Limite de caracteres, termos proibidos e presença da oferta. Se reprovar, a IA tem uma chance de corrigir; se reprovar de novo, o problema aparece na tela |
| Aviso | "Mensagem automática da Vitaliza", com a saída da lista, acrescentado pelo código |

No canal CS, o texto é um roteiro para o atendente, não uma mensagem para o cliente. Por isso, os termos proibidos não são conferidos nele.

## Amostra pública

São 135 assinantes, sem ID nem datas e com valores arredondados. Cada um pertence a um grupo de pelo menos 20 pessoas da base com o mesmo plano, faixa de idade, tempo de casa, canal e persona. A amostra foi montada para mostrar todas as situações e não representa as proporções da base; para isso, use a tabela do plano do mês.

## Arquivos

| Arquivo | Função |
|---|---|
| `src/app/app.py` | Tela |
| `src/app/estilo.css` | Cores e espaços |
| `src/app/nucleo.py` | Score, regra e simulação |
| `src/app/mensagem.py` | Prompt, chamada à IA e conferência |
| `src/app/briefing.json` | Conteúdo do briefing, editável por Negócios |
| `src/app/amostra.py` | Gera a amostra e os pesos em `src/app/demonstracao/` |
| `src/app/pregerar.py` | Gera e salva as mensagens da amostra (precisa da chave) |
| `tests/test_app.py` | Testes |

## Limites

- Nenhuma mensagem real foi gerada ainda: falta a chave. Até lá, o app mostra um texto fixo, identificado como "sem IA".
- O custo por mensagem (R$ 0,0016) ainda é premissa; `pregerar.py` informa o valor medido.
- O modelo exagera o risco nos planos mensais. O app avisa quando isso acontece.
- A regra e o briefing são provisórios até a validação de Negócios.
