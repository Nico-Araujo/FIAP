# CardioIA Mobile

Aplicativo React Native + Expo desenvolvido por [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/). Usa o mesmo [contrato da API](../docs/contrato-api.md) da Web. O pacote Android é `com.cardioia.fase7`; `preview` no EAS gera APK.

## Desenvolvimento local

```bash
npm ci
EXPO_PUBLIC_CONFIG_URL=https://nico-cardioia-fase7.vercel.app/runtime-config.json npx expo start
```

A URL deve apontar para a configuração pública da Web integrada. O aplicativo lê `api_base_url` desse arquivo e usa a API por HTTPS. A sessão e as credenciais não são incorporadas ao bundle. A análise exibe sua medição de origem para que um resultado anterior não seja confundido com a leitura atual.

## Build e instalação

O projeto EAS de entrega é [@nico-araujo/cardioia-fase7](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7). O perfil `preview` define `EXPO_PUBLIC_CONFIG_URL` em `eas.json` e gera um APK de distribuição interna. O build verifica a URL antes de instalar as dependências.

```bash
npx eas-cli login
npx eas-cli build --platform android --profile preview
```

[Baixe o APK de entrega](https://expo.dev/artifacts/eas/yThsjI3TQKRuaBoJCp7nMaZosOtBSa6_FkIgCPejPNE.apk) ou consulte a [página do build](https://expo.dev/accounts/nico-araujo/projects/cardioia-fase7/builds/60665000-5a66-461e-a7f6-2c25a1c68513). Abra o arquivo em um Android, permita a instalação pelo navegador ou gerenciador de arquivos se o sistema pedir e entre com a conta de demonstração. Se uma versão preliminar assinada com outra chave já estiver instalada, remova-a antes de instalar o APK de entrega. O [roteiro de validação](../docs/entrega/roteiro-validacao.md) descreve como conferir login, leitura, risco e análise em aparelho real.

Os dados e protocolos são sintéticos e acadêmicos. O aplicativo não se destina a decisões clínicas.

## Perfis no LinkedIn

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/)
