# Documentação da entrega

O relatório final descreve a arquitetura, as publicações Web e Android e os testes concluídos em quatro páginas. O login e as leituras foram verificados no [Galaxy S23 FE com Android 16](../evidencias/android_s23_fe.jpg).

- [Relatório final em PDF](../../output/pdf/CardioIA-Fase7-Relatorio-Final.pdf)
- [Texto editável do relatório](relatorio-tecnico.md)
- [Diagrama da arquitetura em SVG](arquitetura.svg)
- [Vídeo demonstrativo em MP4, 2min03s](../../output/video/CardioIA-Fase7-Demonstracao.mp4)
- [Roteiro de validação e do vídeo](roteiro-validacao.md)
- [Evidência da integração Wokwi, API e IA](../evidencias/iot_validacao.md)

Para atualizar o PDF, edite `relatorio-tecnico.md`. Para atualizar a figura, edite `diagrama()` em `gerar-relatorio.py`. Execute a partir da raiz do repositório com Python e `reportlab` instalados:

```bash
python docs/entrega/gerar-relatorio.py
```

O script procura as fontes Liberation Sans Regular e Bold em `/usr/share/fonts/truetype/liberation`. Se estiverem em outra pasta, indique-a em `CARDIOIA_REPORT_FONT_DIR`. A geração atualiza o SVG e o PDF. Abra o PDF para conferir a diagramação e o limite de cinco páginas antes da entrega.

## Perfis no LinkedIn

- [Nicolas Antonio Silva Araujo](https://www.linkedin.com/in/nicolas--araujo/)
- [Vitória Pereira Bagatin](https://www.linkedin.com/in/vitoria-bagatin-31ba88266/)
