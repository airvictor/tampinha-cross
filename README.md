# Tampinha Cross

Corrida de tampinhas de garrafa em pistas de areia, inspirada na brincadeira de infância.
Cada jogador dá petelecos na sua tampinha (metal, plástico ou rolha) para percorrer uma pista
cheia de obstáculos. Saiu da pista, perde a vez.

## Estado atual

| Versão | Onde | Situação |
|---|---|---|
| v0.1 — protótipo | `legacy/prototype-v0.1/index.html` | Preservado intacto, jogável |
| v0.2 — fundação modular | `src/` (Fase 01) | Em construção |

## Rodar o protótipo v0.1

Abra `legacy/prototype-v0.1/index.html` direto no navegador. Não precisa de instalação.

## Regras do jogo (v0.1)

- **Peteleco:** arraste para trás e solte; quanto mais forte, mais a mira treme.
- **Largada:** 1 peteleco. Depois, 2 por rodada.
- **3 petelecos:** pegando uma vela na pista ou parando numa área especial (vale para a rodada seguinte).
- **Saiu da pista:** volta para a margem por onde saiu e perde a vez.

## Teste de regressão (golden master)

`tests/golden/baseline-v0.1.json` guarda o comportamento exato do v0.1: 4 partidas de 120 petelecos,
com relógio falso e sorteio fixo, gravadas por `tools/golden.py`. Toda refatoração precisa reproduzir
esse resultado.

```bash
pip install playwright && playwright install chromium
python3 tools/golden.py file://$PWD/legacy/prototype-v0.1/index.html /tmp/out.json
cmp /tmp/out.json tests/golden/baseline-v0.1.json && echo "comportamento idêntico"
```

> O script usa `executable_path='/usr/bin/google-chrome'`. Ajuste para o navegador da sua máquina se precisar.
