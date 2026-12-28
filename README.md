# Guia de Serviços · Laboratório de RAG com Citação e Recusa

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20externas-10b981)
![Eval](https://img.shields.io/badge/Eval-16%2F16%20casos%20sintéticos-6366f1)
![Tests](https://img.shields.io/badge/Unittest-7%2F7%20passing-10b981)

> Protótipo local, offline e com **dados inteiramente sintéticos**. Não representa serviços públicos reais.

Uma busca de serviços só ajuda se a pessoa conseguir distinguir uma resposta sustentada de um chute. Neste laboratório, a API encontra evidências em um pequeno catálogo demonstrativo, cita o trecho exato e se recusa a responder fora do escopo. É uma **baseline extrativa**, com recuperação lexical e sem modelo generativo: uma base de comparação para testar um RAG com LLM mais tarde, não uma prova de desempenho de um LLM.

## Interface em execução

![Tela do Guia de Serviços respondendo com citação D01#horario](docs/images/demo.png)

## Demo de 30 segundos

1. Com Python 3.10+ e sem instalar dependências, execute `python app.py` e abra `http://127.0.0.1:8012`.
2. Pergunte **Qual o horário da Biblioteca Aurora?** A resposta mostra o trecho e o identificador `D01#horario`.
3. Pergunte **Qual o telefone da Biblioteca Aurora?** O sistema recusa, sem apresentar fonte inexistente.

No Windows, se `python` não estiver no PATH, tente `py -3 app.py`. Para usar a CLI: `python app.py --pergunta "Qual o horário da Biblioteca Aurora?"`. Para encerrar o servidor local, `Ctrl+C`.

## Fluxo da arquitetura

```text
Pergunta → normalização → busca de entidade (alias) e intenção
      → apenas uma entidade e uma intenção verificadas?
            não → recusa sem citação
            sim → trecho exato do corpus + ID estável
```

| Arquivo | Papel |
| --- | --- |
| `corpus.json` | Quatro fichas inventadas e fragmentos de evidência; nunca use como fonte real. |
| `guide.py` | Seleção lexical, política de recusa e composição extrativa. |
| `app.py` | CLI e servidor HTTP local (`GET /api/pergunta?q=...`; entrada inválida devolve `400`). |
| `index.html` | Interface simples de pergunta e evidência, servida pelo próprio app. |
| `eval_cases.json` | Fixtures explícitas de perguntas respondíveis e recusáveis. |

## Verificação reproduzível

```sh
python evaluate.py
python -m unittest -v
```

A avaliação confere decisão, ID de cada fonte e igualdade literal entre resposta e trecho citado. São **16 casos sintéticos** escritos junto ao protótipo (8 respondíveis e 8 recusáveis), não um conjunto independente de validação. A suíte adicional (**7 testes**) cobre a interface servida, respostas e recusas por HTTP e erros `400`/`404`. Resultados não equivalem à precisão em produção.

## Limites e próxima iteração

O vocabulário é pequeno e a recusa é conservadora, mas nem toda intenção ou cláusula extra é detectada. Não cobre localização, horário real, urgências, feriados ou dados pessoais. Não há embeddings, chamadas a serviços externos nem LLM. Antes de incorporar um gerador, congele um conjunto de perguntas independente, com consultas compostas e dados conflitantes, e compare taxa de recusa indevida, respostas sem fonte e acerto de citações contra esta baseline. Para fontes reais, revise termos de uso, vigência, atualizações e acessibilidade; não invente campos ausentes.
