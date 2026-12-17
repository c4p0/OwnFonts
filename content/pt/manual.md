---
title: "Manual de utilização"
description: "Como criar, ajustar e instalar a sua fonte com o OwnFonts, passo a passo."
layout: "legal"
translation_note: false
updated: "17 de dezembro de 2026"
---

Com o OwnFonts transforma a sua letra numa fonte que pode instalar no computador ou usar num site. Só precisa de uma impressora (ou de um tablet para desenhar sobre o PDF), de uma caneta de feltro preta e de um scanner ou do telemóvel. É gratuito e não precisa de conta para criar uma fonte.

## 1. Escolha um modelo {#plantilla}

Em «Escolha o seu modelo» há modelos para seis escritas: latina, grega, cirílica, japonesa, chinesa e coreana. Para o alfabeto latino:

| Modelo | Para quê |
|---|---|
| Maiúsculas | Letreiros e títulos: só maiúsculas, números e sinais |
| Básico | Uso diário: maiúsculas, minúsculas, números, ñ e pontuação |
| Básico + símbolos | Textos com símbolos: o anterior mais @ # € % & e outros |
| Básico + diacríticos | Polaco, curdo, neerlandês: ą ę ż ł, ç ê î û ş, è ë ï… |
| Completo | Cobertura máxima |

Quantos mais caracteres desenhar, mais completa será a fonte. Não precisa de desenhar letras com acento ou trema: são compostas a partir da letra e do acento que desenhar. Clique em «Descarregar PDF» e imprima todas as páginas a **100 %**, sem «ajustar à página».

## 2. Preencha-o {#rellenar}

A secção «Como preencher o modelo» da página inicial mostra-o com uma animação. Em resumo:

- Cada célula tem três linhas cinzentas: a **linha de base**, onde assentam todas as letras; a do **meio**, que marca a altura das minúsculas; e a **superior**, que marca a das maiúsculas e dos números.
- As letras com haste para cima (b, d, h, k, l, t) chegam à linha superior; as que descem (g, j, p, q, y) passam abaixo da linha de base.
- Use caneta de feltro ou esferográfica **preta**, com traço firme. Desenhe dentro da célula, sem tocar nas margens nem no carácter impresso.
- Mantenha o mesmo tamanho em todas as letras: assim a fonte fica uniforme.
- Se se enganar, é melhor imprimir outra vez essa página do que riscar.

## 3. Digitalize-o e envie-o {#subir}

- Digitalize cada página inteira, direita e com boa luz. Com o telemóvel, fotografe de cima, sem sombras e sem cortar as margens da folha.
- **PNG** é o formato mais rápido (cerca de um minuto); JPEG também serve e PDF demora um pouco mais. Máximo de 50 MB por ficheiro.
- Em «Envie o seu modelo» escreva o «Nome da sua fonte», escolha o «Modelo que usou» (o mesmo que imprimiu) e envie cada página na sua caixa. Se tiver um PDF com todas as páginas, envie-o na primeira e deixe as outras vazias.
- Se o modelo não corresponder ou uma página não for reconhecida, o OwnFonts avisa: confirme que escolheu o modelo certo e que a fotografia mostra a folha inteira.

## 4. Descarregue a sua fonte {#descargar}

No fim verá um texto escrito com a sua fonte e os botões de descarga:

- **TTF** ou **OTF** para a instalar no computador; **WOFF2** para a usar num site.
- «Amostra em PDF»: uma folha com a sua fonte em vários tamanhos e todos os seus caracteres.
- Se ficaram caracteres por desenhar, é indicado quais: aparecerão noutra fonte.

A sua fonte fica guardada no OwnFonts e não expira, mas não aparece em nenhuma lista: descarregue-a agora. Neste navegador também a verá no editor, em «Geradas neste navegador». Com uma conta pode marcar «Guardar na minha conta» (privada, até 20 fontes) para a encontrar em «As minhas fontes». «Partilhar a minha fonte com a comunidade» publica-a com a licença livre que escolher; sem iniciar sessão é publicada como «Desconhecido» e não a poderá retirar (ver os [termos](../terminos/#compartidas)).

## 5. Experimente-a {#probar}

Em «Experimente a sua fonte» escreva qualquer texto e compare a sua fonte com as da comunidade e com fontes livres. Também pode carregar uma fonte do seu computador com «Carregar fonte (.ttf, .otf, .woff)».

## 6. Ajuste-a no editor {#editor}

«Ajuste a sua fonte» (experimental) altera uma fonte gerada neste navegador, uma de «As minhas fontes» ou uma que envie do seu computador. A pré-visualização atualiza-se ao mover cada controlo; se não, clique em «Atualizar pré-visualização». As opções estão em secções expansíveis:

- **Espaçamento** e **Kerning**: o espaço entre letras e o ajuste entre pares concretos (AV, To…). «Kerning automático» calcula-o automaticamente.
- **Efeitos de estilo**: espessura, largura, inclinação, suavização, efeito esboço, contorno e grelha para toda a fonte.
- **Corrigir uma letra**: suba, desça, mude o tamanho ou retoque à mão uma letra concreta.
- **Ligaduras**: letras unidas com um desenho próprio (fi, th…), com o seu modelo. Sem desenhar nada, em **Ligaduras sem modelo** junta duas letras ajustando a distância e a altura.
- **Cursiva ligada** e **Variantes de letras**: com os seus modelos, minúsculas que se ligam entre si e versões alternativas de cada letra que se alternam ao escrever, para um aspeto mais natural.
- **Versões**: guarde os ajustes com um nome para voltar a eles.

«Guardar alterações» aplica os ajustes à sua fonte (parte-se sempre do desenho original, por isso nada se perde). «Guardar como nova fonte» cria outra fonte em «As minhas fontes» e deixa a original como estava. Também pode descarregar diretamente o resultado em qualquer formato.

## 7. Instale-a {#instalar}

- **Windows:** clique direito no ficheiro TTF ou OTF → «Instalar».
- **macOS:** duplo clique no ficheiro → «Instalar» no Catálogo de Tipos de Letra.
- **Linux:** duplo clique e «Instalar», ou copie o ficheiro para `~/.local/share/fonts`.
- **Web:** use o WOFF2 com uma regra `@font-face` no seu CSS.

Depois de a instalar, reinicie o programa onde a quer usar. Em telemóveis e tablets, instalar fontes depende do sistema e de cada aplicação.

## 8. Problemas frequentes {#problemas}

- **Letras cortadas ou com manchas:** o traço tocava a margem da célula ou a fotografia tinha sombras. Repita essa página.
- **Letras de tamanhos diferentes:** respeite as linhas de referência; no editor, «Corrigir uma letra» permite corrigir uma letra isolada.
- **Falta um carácter:** não estava no modelo que usou. Escolha um modelo mais completo.
- **A geração demora ou falha:** os PDF grandes demoram mais. Se falhar, experimente com PNG ou tente mais tarde.

## 9. Ajuda {#ayuda}

Dúvidas, erros ou ideias? Abra uma ocorrência no [repositório do OwnFonts](https://github.com/c4p0/OwnFonts/issues). É pública: não escreva o seu email nem outros dados pessoais. As condições de utilização e a privacidade estão nos [termos e condições](../terminos/).
