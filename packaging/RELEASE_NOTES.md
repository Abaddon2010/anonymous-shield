**Atualização de segurança recomendada para todos.** Na 1.8.5 e anteriores, a tela podia mostrar uma proteção que não estava ativa.

## Proteção
- O kill-switch agora bloqueia de verdade no firewall.
- Se o Tor cair com a proteção ligada, a internet **continua bloqueada** até ele voltar ou você clicar em "Restaurar internet".
- A tela mostra só o que o sistema confirma e avisa se algo mudar.
- Pontes ou proxy inválidos impedem a conexão, em vez de conectar direto.
- Evitar os países dos "Olhos" (5/9/14) voltou a funcionar.

## Contas
- Trocar a senha não tranca mais o perfil. Se o seu ficou trancado, entre com a senha **nova**.
- A senha de coação pode ser configurada, e excluir um perfil apaga o cofre.

## Tor
- Windows: Tor 0.4.9.12 → **0.4.9.18**, com a assinatura oficial conferida. No Linux, o app usa o Tor do sistema.

## Interface
- Menu lateral novo, com ícones próprios, itens alinhados e reordenação mais clara.

## Limites conhecidos
- Windows: programas que já têm permissão própria de saída no firewall ainda podem escapar do bloqueio.
- Pontes snowflake e webtunnel não funcionam com o firewall ligado.
- Discord, Telegram e outros apps podem ignorar o Tor; o app pede confirmação antes de abri-los sem firewall.
- Para navegar com anonimato, prefira o [Tor Browser](https://www.torproject.org/download/).

## Arquivos
- Windows: `AnonymousShield-Setup-1.9.0.exe` (instalador) ou `AnonymousShield.exe` (portátil).
- Linux (Debian/Ubuntu): `anonymous-shield_1.9.0_amd64.deb`.
- `SHA256SUMS.txt` confere os downloads.

Lista completa no [changelog](https://github.com/Abaddon2010/anonymous-shield/blob/v1.9.0/anonymous-shield/CHANGELOG.md). Licença dupla Apache-2.0 / GPL-3.0.
