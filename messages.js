// Mensajes del servidor para el usuario, por idioma (ver lang.js).
// {nombre} se sustituye; un valor puede ser otro mensaje (p. ej. el nombre de
// la plantilla). Si falta un idioma se usa el español.
module.exports = {
  // ---- plantillas ----
  tpl_mayusculas: { es: 'Mayúsculas', en: 'Capitals', it: 'Maiuscole', ca: 'Majúscules', pt: 'Maiúsculas', de: 'Großbuchstaben', ja: '大文字' },
  tpl_basica: { es: 'Básica', en: 'Basic', it: 'Base', ca: 'Bàsica', pt: 'Básico', de: 'Basis', ja: 'ベーシック' },
  'tpl_basica-simbolos': { es: 'Básica + símbolos', en: 'Basic + symbols', it: 'Base + simboli', ca: 'Bàsica + símbols', pt: 'Básico + símbolos', de: 'Basis + Symbole', ja: 'ベーシック＋記号' },
  tpl_ligaduras: { es: 'Ligaduras', en: 'Ligatures', it: 'Legature', ca: 'Lligadures', pt: 'Ligaduras', de: 'Ligaturen', ja: '合字' },
  tpl_cursiva: { es: 'Cursiva enlazada', en: 'Joined script', it: 'Corsivo legato', ca: 'Cursiva enllaçada', pt: 'Cursiva ligada', de: 'Verbundene Schreibschrift', ja: '連結筆記体' },
  tpl_completa: { es: 'Completa', en: 'Complete', it: 'Completo', ca: 'Completa', pt: 'Completo', de: 'Vollständig', ja: 'フルセット' },
  tpl_kana: { es: 'Kana', en: 'Kana', it: 'Kana', ca: 'Kana', pt: 'Kana', de: 'Kana', ja: 'かな' },
  'tpl_kana-kanji1': { es: 'Kana + kanji 1', en: 'Kana + kanji 1', it: 'Kana + kanji 1', ca: 'Kana + kanji 1', pt: 'Kana + kanji 1', de: 'Kana + Kanji 1', ja: 'かな＋1年生の漢字' },
  'tpl_kana-kanji2': { es: 'Kana + kanji 1 y 2', en: 'Kana + kanji 1 & 2', it: 'Kana + kanji 1 e 2', ca: 'Kana + kanji 1 i 2', pt: 'Kana + kanji 1 e 2', de: 'Kana + Kanji 1 und 2', ja: 'かな＋1・2年生の漢字' },
  tpl_griego: { es: 'Griego', en: 'Greek', it: 'Greco', ca: 'Grec', pt: 'Grego', de: 'Griechisch', ja: 'ギリシャ文字' },
  'tpl_griego-latino': { es: 'Griego + latino', en: 'Greek + Latin', it: 'Greco + latino', ca: 'Grec + llatí', pt: 'Grego + latino', de: 'Griechisch + Latein', ja: 'ギリシャ文字＋ラテン文字' },
  tpl_ruso: { es: 'Ruso', en: 'Russian', it: 'Russo', ca: 'Rus', pt: 'Russo', de: 'Russisch', ja: 'ロシア語' },
  'tpl_ruso-latino': { es: 'Ruso + latino', en: 'Russian + Latin', it: 'Russo + latino', ca: 'Rus + llatí', pt: 'Russo + latino', de: 'Russisch + Latein', ja: 'ロシア語＋ラテン文字' },
  my_quota: { es: 'Ya tienes {max} fuentes guardadas: borra alguna para guardar otra.', en: 'You already have {max} saved fonts: delete one to save another.', it: 'Hai già {max} font salvati: eliminane uno per salvarne un altro.', ca: 'Ja tens {max} fonts desades: esborra’n alguna per desar-ne una altra.', pt: 'Já tem {max} fontes guardadas: apague uma para guardar outra.', de: 'Du hast bereits {max} Schriften gespeichert: Lösche eine, um eine weitere zu speichern.', ja: '保存済みのフォントがすでに {max} 件あります。別のフォントを保存するには、どれかを削除してください。' },
  tpl_variantes: { es: 'Variantes', en: 'Variants', it: 'Varianti', ca: 'Variants', pt: 'Variantes', de: 'Varianten', ja: 'バリエーション' },
  var_type: { es: 'Sube una imagen (PNG o JPG) o un PDF de la plantilla de variantes', en: 'Upload an image (PNG or JPG) or a PDF of the variants template', it: 'Carica un’immagine (PNG o JPG) o un PDF del modello delle varianti', ca: 'Puja una imatge (PNG o JPG) o un PDF de la plantilla de variants', pt: 'Carregue uma imagem (PNG ou JPG) ou um PDF do modelo de variantes', de: 'Lade ein Bild (PNG oder JPG) oder ein PDF der Variantenvorlage hoch', ja: 'バリエーション用テンプレートの画像（PNG または JPG）か PDF をアップロードしてください' },
  var_only_generated: { es: 'Solo se pueden añadir variantes a fuentes creadas en OwnFonts', en: 'Variants can only be added to fonts created in OwnFonts', it: 'Le varianti si possono aggiungere solo ai font creati in OwnFonts', ca: 'Només es poden afegir variants a fonts creades a OwnFonts', pt: 'Só é possível acrescentar variantes a fontes criadas no OwnFonts', de: 'Varianten lassen sich nur zu in OwnFonts erstellten Schriften hinzufügen', ja: 'バリエーションは OwnFonts で作ったフォントにのみ追加できます' },
  var_busy: { es: 'Ya se está procesando una plantilla de variantes para esta fuente', en: 'A variants template is already being processed for this font', it: 'Un modello delle varianti è già in elaborazione per questo font', ca: 'Ja s’està processant una plantilla de variants per a aquesta font', pt: 'Já está a ser processado um modelo de variantes para esta fonte', de: 'Für diese Schrift wird bereits eine Variantenvorlage verarbeitet', ja: 'このフォントのバリエーション用テンプレートはすでに処理中です' },
  var_mismatch: { es: 'La imagen no parece la plantilla de variantes. Sube la página completa y bien iluminada.', en: 'The image doesn\'t look like the variants template. Upload the whole page, well lit.', it: 'L’immagine non sembra il modello delle varianti. Carica la pagina intera e ben illuminata.', ca: 'La imatge no sembla la plantilla de variants. Puja la pàgina sencera i ben il·luminada.', pt: 'A imagem não parece o modelo de variantes. Carregue a página inteira e bem iluminada.', de: 'Das Bild sieht nicht nach der Variantenvorlage aus. Lade die ganze, gut beleuchtete Seite hoch.', ja: '画像がバリエーション用テンプレートに見えません。明るい場所でページ全体を写してください。' },
  var_none: { es: 'No se encontraron variantes dibujadas en la plantilla.', en: 'No drawn variants were found on the template.', it: 'Nel modello non sono state trovate varianti disegnate.', ca: 'No s’han trobat variants dibuixades a la plantilla.', pt: 'Não foram encontradas variantes desenhadas no modelo.', de: 'Auf der Vorlage wurden keine gezeichneten Varianten gefunden.', ja: 'テンプレートに書かれたバリエーションが見つかりませんでした。' },
  var_align: { es: 'No se pudo alinear la imagen con la plantilla de variantes. Comprueba que se vean las cuatro marcas de las esquinas.', en: 'Couldn\'t align the image with the variants template. Make sure all four corner marks are visible.', it: 'Impossibile allineare l’immagine al modello delle varianti. Controlla che si vedano i quattro segni degli angoli.', ca: 'No s’ha pogut alinear la imatge amb la plantilla de variants. Comprova que es vegin les quatre marques de les cantonades.', pt: 'Não foi possível alinhar a imagem com o modelo de variantes. Verifique se as quatro marcas dos cantos estão visíveis.', de: 'Das Bild ließ sich nicht an der Variantenvorlage ausrichten. Prüfe, ob alle vier Eckmarken sichtbar sind.', ja: '画像をバリエーション用テンプレートに合わせられませんでした。四隅のマークがすべて写っているか確認してください。' },
  var_read: { es: 'No se pudieron leer las variantes de la imagen. Prueba con un escaneo más nítido.', en: 'Couldn\'t read the variants from the image. Try a sharper scan.', it: 'Impossibile leggere le varianti dall’immagine. Prova con una scansione più nitida.', ca: 'No s’han pogut llegir les variants de la imatge. Prova amb un escaneig més nítid.', pt: 'Não foi possível ler as variantes da imagem. Tente uma digitalização mais nítida.', de: 'Die Varianten konnten nicht aus dem Bild gelesen werden. Versuche einen schärferen Scan.', ja: '画像からバリエーションを読み取れませんでした。より鮮明なスキャンでお試しください。' },
  glyph_unknown: { es: 'Esa letra no está en la fuente', en: 'That letter isn\'t in the font', it: 'Quella lettera non è nel font', ca: 'Aquesta lletra no és a la font', pt: 'Essa letra não está na fonte', de: 'Dieser Buchstabe ist nicht in der Schrift', ja: 'その文字はフォントにありません' },
  glyph_image: { es: 'No se pudo usar el dibujo de la letra', en: 'Couldn\'t use the letter drawing', it: 'Impossibile usare il disegno della lettera', ca: 'No s’ha pogut fer servir el dibuix de la lletra', pt: 'Não foi possível usar o desenho da letra', de: 'Die Zeichnung des Buchstabens konnte nicht verwendet werden', ja: '文字の描画を使えませんでした' },
  'tpl_zh-hans-1': { es: 'Simplificado · básico', en: 'Simplified · basic', it: 'Semplificato · base', ca: 'Simplificat · bàsic', pt: 'Simplificado · básico', de: 'Kurzzeichen · Basis', ja: '簡体字 · 基本' },
  'tpl_zh-hans-3': { es: 'Simplificado · medio', en: 'Simplified · medium', it: 'Semplificato · medio', ca: 'Simplificat · mitjà', pt: 'Simplificado · médio', de: 'Kurzzeichen · Mittel', ja: '簡体字 · 標準' },
  'tpl_zh-hans-5': { es: 'Simplificado · amplio', en: 'Simplified · large', it: 'Semplificato · ampio', ca: 'Simplificat · ampli', pt: 'Simplificado · amplo', de: 'Kurzzeichen · Groß', ja: '簡体字 · 拡張' },
  'tpl_zh-hant-1': { es: 'Tradicional · básico', en: 'Traditional · basic', it: 'Tradizionale · base', ca: 'Tradicional · bàsic', pt: 'Tradicional · básico', de: 'Langzeichen · Basis', ja: '繁体字 · 基本' },
  'tpl_zh-hant-3': { es: 'Tradicional · medio', en: 'Traditional · medium', it: 'Tradizionale · medio', ca: 'Tradicional · mitjà', pt: 'Tradicional · médio', de: 'Langzeichen · Mittel', ja: '繁体字 · 標準' },
  'tpl_zh-hant-5': { es: 'Tradicional · amplio', en: 'Traditional · large', it: 'Tradizionale · ampio', ca: 'Tradicional · ampli', pt: 'Tradicional · amplo', de: 'Langzeichen · Groß', ja: '繁体字 · 拡張' },
  'tpl_ko-jamo': { es: 'Jamo', en: 'Jamo', it: 'Jamo', ca: 'Jamo', pt: 'Jamo', de: 'Jamo', ja: '字母' },
  'tpl_ko-silabas': { es: 'Jamo + 240 sílabas', en: 'Jamo + 240 syllables', it: 'Jamo + 240 sillabe', ca: 'Jamo + 240 síl·labes', pt: 'Jamo + 240 sílabas', de: 'Jamo + 240 Silben', ja: '字母＋240音節' },
  pages_text_one: { es: 'la página', en: 'the page', it: 'la pagina', ca: 'la pàgina', pt: 'a página', de: 'die Seite', ja: 'ページ' },
  pages_text_many: { es: 'las {n} páginas', en: 'the {n} pages', it: 'le {n} pagine', ca: 'les {n} pàgines', pt: 'as {n} páginas', de: 'die {n} Seiten', ja: '{n} ページすべて' },
  which_one: { es: 'La imagen', en: 'The image', it: "L'immagine", ca: 'La imatge', pt: 'A imagem', de: 'Das Bild', ja: '画像' },
  which_page: { es: 'La imagen de la página {page}', en: 'The image for page {page}', it: "L'immagine della pagina {page}", ca: 'La imatge de la pàgina {page}', pt: 'A imagem da página {page}', de: 'Das Bild für Seite {page}', ja: '{page} ページ目の画像' },

  // ---- subida y generación ----
  file_type: {
    es: 'Solo se aceptan archivos PNG, JPEG o PDF («{file}» no es válido)',
    en: 'Only PNG, JPEG or PDF files are accepted ("{file}" is not valid)',
    it: 'Sono accettati solo file PNG, JPEG o PDF ("{file}" non è valido)',
    ca: 'Només s’accepten fitxers PNG, JPEG o PDF («{file}» no és vàlid)',
    pt: 'Só são aceites ficheiros PNG, JPEG ou PDF («{file}» não é válido)',
    de: 'Nur PNG-, JPEG- oder PDF-Dateien sind erlaubt („{file}“ ist ungültig)',
    ja: 'PNG・JPEG・PDF ファイルのみ使用できます（「{file}」は無効です）'
  },
  file_size: {
    es: 'Cada archivo debe pesar menos de {mb} MB', en: 'Each file must be smaller than {mb} MB', it: 'Ogni file deve pesare meno di {mb} MB',
    ca: 'Cada fitxer ha de pesar menys de {mb} MB', pt: 'Cada ficheiro deve ter menos de {mb} MB', de: 'Jede Datei muss kleiner als {mb} MB sein', ja: '各ファイルは {mb} MB 未満にしてください'
  },
  share_login: {
    es: 'Inicia sesión para compartir tu fuente con la comunidad', en: 'Sign in to share your font with the community', it: 'Accedi per condividere il tuo font con la community',
    ca: 'Inicia la sessió per compartir la teva font amb la comunitat', pt: 'Inicie sessão para partilhar a sua fonte com a comunidade', de: 'Melde dich an, um deine Schrift mit der Community zu teilen', ja: 'コミュニティでフォントを共有するにはログインしてください'
  },
  captcha_missing: { es: 'Falta la verificación anti-bots: recarga la página e inténtalo de nuevo', en: 'The anti-bot check is missing: reload the page and try again', it: 'Manca la verifica anti-bot: ricarica la pagina e riprova', ca: 'Falta la verificació antibots: torna a carregar la pàgina i prova-ho de nou', pt: 'Falta a verificação anti-bots: recarregue a página e tente novamente', de: 'Die Anti-Bot-Prüfung fehlt: Lade die Seite neu und versuche es noch einmal', ja: 'ボット対策の確認がありません。ページを再読み込みしてもう一度お試しください' },
  captcha_invalid: { es: 'La verificación anti-bots no es válida o ha caducado: inténtalo de nuevo', en: 'The anti-bot check is invalid or has expired: please try again', it: 'La verifica anti-bot non è valida o è scaduta: riprova', ca: 'La verificació antibots no és vàlida o ha caducat: torna-ho a provar', pt: 'A verificação anti-bots não é válida ou expirou: tente novamente', de: 'Die Anti-Bot-Prüfung ist ungültig oder abgelaufen: Versuche es noch einmal', ja: 'ボット対策の確認が無効か期限切れです。もう一度お試しください' },
  captcha_error: { es: 'No se pudo comprobar la verificación anti-bots', en: 'The anti-bot check could not be verified', it: 'Impossibile controllare la verifica anti-bot', ca: 'No s\'ha pogut comprovar la verificació antibots', pt: 'Não foi possível confirmar a verificação anti-bots', de: 'Die Anti-Bot-Prüfung konnte nicht bestätigt werden', ja: 'ボット対策の確認を検証できませんでした' },
  template_unknown: { es: 'Plantilla desconocida', en: 'Unknown template', it: 'Modello sconosciuto', ca: 'Plantilla desconeguda', pt: 'Modelo desconhecido', de: 'Unbekannte Vorlage', ja: '不明なテンプレートです' },
  pdf_pages: {
    es: 'El PDF tiene {pages} página(s); la plantilla {name} tiene {n}', en: 'The PDF has {pages} page(s); the {name} template has {n}',
    it: 'Il PDF ha {pages} pagina/e; il modello {name} ne ha {n}', ca: 'El PDF té {pages} pàgina/es; la plantilla {name} en té {n}',
    pt: 'O PDF tem {pages} página(s); o modelo {name} tem {n}', de: 'Das PDF hat {pages} Seite(n); die Vorlage {name} hat {n}', ja: 'PDF は {pages} ページですが、テンプレート「{name}」は {n} ページです'
  },
  pages_one: {
    es: 'La plantilla {name} tiene 1 página: sube una sola imagen o PDF', en: 'The {name} template has 1 page: upload a single image or PDF',
    it: 'Il modello {name} ha 1 pagina: carica una sola immagine o un PDF', ca: 'La plantilla {name} té 1 pàgina: puja una sola imatge o PDF',
    pt: 'O modelo {name} tem 1 página: envie uma única imagem ou PDF', de: 'Die Vorlage {name} hat 1 Seite: Lade ein einzelnes Bild oder PDF hoch', ja: 'テンプレート「{name}」は 1 ページです：画像または PDF を 1 つだけアップロードしてください'
  },
  pages_many: {
    es: 'La plantilla {name} tiene {n} páginas: sube {n} imágenes, o un único PDF con las {n} páginas',
    en: 'The {name} template has {n} pages: upload {n} images, or a single PDF with all {n} pages',
    it: 'Il modello {name} ha {n} pagine: carica {n} immagini o un unico PDF con tutte le {n} pagine',
    ca: 'La plantilla {name} té {n} pàgines: puja {n} imatges, o un únic PDF amb les {n} pàgines',
    pt: 'O modelo {name} tem {n} páginas: envie {n} imagens ou um único PDF com as {n} páginas',
    de: 'Die Vorlage {name} hat {n} Seiten: Lade {n} Bilder hoch oder ein einziges PDF mit allen {n} Seiten',
    ja: 'テンプレート「{name}」は {n} ページです：画像を {n} 枚、または {n} ページすべてを含む PDF を 1 つアップロードしてください'
  },
  mismatch_order: {
    es: '{which} parece ser la página {page} de la plantilla {name}. Revisa el orden de las páginas.',
    en: '{which} looks like page {page} of the {name} template. Check the order of the pages.',
    it: '{which} sembra essere la pagina {page} del modello {name}. Controlla l’ordine delle pagine.',
    ca: '{which} sembla la pàgina {page} de la plantilla {name}. Revisa l’ordre de les pàgines.',
    pt: '{which} parece ser a página {page} do modelo {name}. Verifique a ordem das páginas.',
    de: '{which} scheint Seite {page} der Vorlage {name} zu sein. Prüfe die Reihenfolge der Seiten.',
    ja: '{which}はテンプレート「{name}」の {page} ページ目のようです。ページの順番を確認してください。'
  },
  mismatch_other: {
    es: '{which} parece ser de la plantilla {other} (página {page}), pero elegiste {name}. Elige la plantilla correcta o sube la que corresponde.',
    en: '{which} looks like the {other} template (page {page}), but you chose {name}. Choose the right template or upload the matching one.',
    it: '{which} sembra del modello {other} (pagina {page}), ma hai scelto {name}. Scegli il modello giusto o carica quello corrispondente.',
    ca: '{which} sembla de la plantilla {other} (pàgina {page}), però has triat {name}. Tria la plantilla correcta o puja la que correspon.',
    pt: '{which} parece ser do modelo {other} (página {page}), mas escolheu {name}. Escolha o modelo correto ou envie o correspondente.',
    de: '{which} scheint zur Vorlage {other} (Seite {page}) zu gehören, du hast aber {name} gewählt. Wähle die richtige Vorlage oder lade die passende hoch.',
    ja: '{which}はテンプレート「{other}」（{page} ページ目）のようですが、「{name}」が選択されています。正しいテンプレートを選ぶか、対応する画像をアップロードしてください。'
  },
  mismatch: {
    es: '{which} no corresponde a la plantilla {name}. Comprueba que sea esa plantilla, completa, con las cuatro esquinas visibles y bien iluminada.',
    en: '{which} does not match the {name} template. Check that it is that template, complete, with all four corners visible and well lit.',
    it: '{which} non corrisponde al modello {name}. Verifica che sia quel modello, intero, con i quattro angoli visibili e ben illuminato.',
    ca: '{which} no correspon a la plantilla {name}. Comprova que sigui aquesta plantilla, completa, amb les quatre cantonades visibles i ben il·luminada.',
    pt: '{which} não corresponde ao modelo {name}. Verifique se é esse modelo, completo, com os quatro cantos visíveis e bem iluminado.',
    de: '{which} passt nicht zur Vorlage {name}. Prüfe, ob es diese Vorlage ist – vollständig, mit allen vier Ecken sichtbar und gut beleuchtet.',
    ja: '{which}はテンプレート「{name}」と一致しません。そのテンプレートで、全体が写り、四隅が見えていて、明るく撮影されているか確認してください。'
  },
  align_fail: {
    es: 'No se pudieron alinear las imágenes con la plantilla {name}. Comprueba que sean {pages}, completas, legibles y en orden.',
    en: 'The images could not be aligned with the {name} template. Check that they are {pages}, complete, legible and in order.',
    it: 'Non è stato possibile allineare le immagini al modello {name}. Verifica che siano {pages}, complete, leggibili e in ordine.',
    ca: 'No s’han pogut alinear les imatges amb la plantilla {name}. Comprova que siguin {pages}, completes, llegibles i en ordre.',
    pt: 'Não foi possível alinhar as imagens com o modelo {name}. Verifique se são {pages}, completas, legíveis e por ordem.',
    de: 'Die Bilder konnten nicht an der Vorlage {name} ausgerichtet werden. Prüfe, ob es {pages} sind – vollständig, lesbar und in der richtigen Reihenfolge.',
    ja: '画像をテンプレート「{name}」に合わせられませんでした。{pages}が揃っていて、全体が写り、読み取れる状態で、正しい順番か確認してください。'
  },
  extract_fail: {
    es: 'No se pudieron extraer los caracteres de las imágenes. Revisa que el escaneo sea nítido y muestre la plantilla completa.',
    en: 'The characters could not be extracted from the images. Check that the scan is sharp and shows the whole template.',
    it: 'Non è stato possibile estrarre i caratteri dalle immagini. Verifica che la scansione sia nitida e mostri il modello intero.',
    ca: 'No s’han pogut extreure els caràcters de les imatges. Revisa que l’escaneig sigui nítid i mostri la plantilla completa.',
    pt: 'Não foi possível extrair os caracteres das imagens. Verifique se a digitalização está nítida e mostra o modelo completo.',
    de: 'Die Zeichen konnten nicht aus den Bildern gelesen werden. Prüfe, ob der Scan scharf ist und die ganze Vorlage zeigt.',
    ja: '画像から文字を取り出せませんでした。スキャンが鮮明で、テンプレート全体が写っているか確認してください。'
  },
  gen_fail: {
    es: 'No se pudo generar la fuente a partir de las imágenes. Revisa que sean {pages} de la plantilla {name} y vuelve a intentarlo.',
    en: 'The font could not be generated from the images. Check that they are {pages} of the {name} template and try again.',
    it: 'Non è stato possibile generare il font dalle immagini. Verifica che siano {pages} del modello {name} e riprova.',
    ca: 'No s’ha pogut generar la font a partir de les imatges. Revisa que siguin {pages} de la plantilla {name} i torna-ho a provar.',
    pt: 'Não foi possível gerar a fonte a partir das imagens. Verifique se são {pages} do modelo {name} e tente novamente.',
    de: 'Aus den Bildern konnte keine Schrift erzeugt werden. Prüfe, ob es {pages} der Vorlage {name} sind, und versuche es erneut.',
    ja: '画像からフォントを作成できませんでした。テンプレート「{name}」の{pages}であることを確認して、もう一度お試しください。'
  },
  job_unknown: { es: 'Trabajo no encontrado o caducado', en: 'Job not found or expired', it: 'Lavoro non trovato o scaduto', ca: 'Treball no trobat o caducat', pt: 'Trabalho não encontrado ou expirado', de: 'Auftrag nicht gefunden oder abgelaufen', ja: '処理が見つからないか、期限切れです' },
  name_invalid: { es: 'Nombre inválido', en: 'Invalid name', it: 'Nome non valido', ca: 'Nom no vàlid', pt: 'Nome inválido', de: 'Ungültiger Name', ja: '名前が無効です' },
  font_not_found: { es: 'Fuente no encontrada', en: 'Font not found', it: 'Font non trovato', ca: 'Font no trobada', pt: 'Fonte não encontrada', de: 'Schrift nicht gefunden', ja: 'フォントが見つかりません' },
  admin_only: {
    es: 'Solo los administradores pueden ver esto', en: 'Only administrators can see this', it: 'Solo gli amministratori possono vederlo',
    ca: 'Només els administradors poden veure-ho', pt: 'Só os administradores podem ver isto', de: 'Nur Administratoren können das sehen', ja: '管理者のみ閲覧できます'
  },
  only_own: {
    es: 'Solo puedes quitar las fuentes que compartiste tú', en: 'You can only remove fonts you shared yourself', it: 'Puoi rimuovere solo i font che hai condiviso tu',
    ca: 'Només pots treure les fonts que has compartit tu', pt: 'Só pode remover as fontes que partilhou', de: 'Du kannst nur Schriften entfernen, die du selbst geteilt hast', ja: '削除できるのは自分が共有したフォントだけです'
  },
  file_param: { es: 'Parámetro file requerido', en: 'The file parameter is required', it: 'Il parametro file è obbligatorio', ca: 'Cal el paràmetre file', pt: 'O parâmetro file é obrigatório', de: 'Der Parameter file fehlt', ja: 'file パラメータが必要です' },
  filename_invalid: { es: 'Nombre de archivo inválido', en: 'Invalid file name', it: 'Nome file non valido', ca: 'Nom de fitxer no vàlid', pt: 'Nome de ficheiro inválido', de: 'Ungültiger Dateiname', ja: 'ファイル名が無効です' },
  download_error: { es: 'Error en la descarga', en: 'Download error', it: 'Errore durante il download', ca: 'Error en la baixada', pt: 'Erro na transferência', de: 'Fehler beim Herunterladen', ja: 'ダウンロード中にエラーが発生しました' },
  internal: { es: 'Error interno', en: 'Internal error', it: 'Errore interno', ca: 'Error intern', pt: 'Erro interno', de: 'Interner Fehler', ja: '内部エラー' },

  // ---- cuentas ----
  login_required: { es: 'Inicia sesión para continuar', en: 'Sign in to continue', it: 'Accedi per continuare', ca: 'Inicia la sessió per continuar', pt: 'Inicie sessão para continuar', de: 'Melde dich an, um fortzufahren', ja: '続けるにはログインしてください' },
  origin: { es: 'Origen no permitido', en: 'Origin not allowed', it: 'Origine non consentita', ca: 'Origen no permès', pt: 'Origem não permitida', de: 'Herkunft nicht erlaubt', ja: '許可されていない送信元です' },
  too_many: { es: 'Demasiados intentos; espera unos minutos', en: 'Too many attempts; wait a few minutes', it: 'Troppi tentativi; attendi qualche minuto', ca: 'Massa intents; espera uns minuts', pt: 'Demasiadas tentativas; aguarde alguns minutos', de: 'Zu viele Versuche; warte ein paar Minuten', ja: '試行回数が多すぎます。数分待ってからお試しください' },
  email_invalid: { es: 'Email no válido', en: 'Invalid email', it: 'Email non valida', ca: 'Correu electrònic no vàlid', pt: 'Email inválido', de: 'Ungültige E-Mail-Adresse', ja: 'メールアドレスが無効です' },
  pw_short: {
    es: 'La contraseña debe tener al menos 8 caracteres', en: 'The password must be at least 8 characters long', it: 'La password deve avere almeno 8 caratteri',
    ca: 'La contrasenya ha de tenir almenys 8 caràcters', pt: 'A palavra-passe deve ter pelo menos 8 caracteres', de: 'Das Passwort muss mindestens 8 Zeichen lang sein', ja: 'パスワードは 8 文字以上にしてください'
  },
  server_account: { es: 'Esta cuenta se gestiona desde el servidor', en: 'This account is managed on the server', it: 'Questo account è gestito dal server', ca: 'Aquest compte es gestiona des del servidor', pt: 'Esta conta é gerida a partir do servidor', de: 'Dieses Konto wird auf dem Server verwaltet', ja: 'このアカウントはサーバー側で管理されています' },
  exists: { es: 'Ya existe una cuenta con ese email.', en: 'An account with that email already exists.', it: 'Esiste già un account con questa email.', ca: 'Ja hi ha un compte amb aquest correu.', pt: 'Já existe uma conta com esse email.', de: 'Es gibt bereits ein Konto mit dieser E-Mail-Adresse.', ja: 'このメールアドレスのアカウントはすでに存在します。' },
  exists_google: {
    es: 'Ya existe una cuenta con ese email. Entra con Google.', en: 'An account with that email already exists. Sign in with Google.', it: 'Esiste già un account con questa email. Accedi con Google.',
    ca: 'Ja hi ha un compte amb aquest correu. Entra amb Google.', pt: 'Já existe uma conta com esse email. Entre com o Google.', de: 'Es gibt bereits ein Konto mit dieser E-Mail-Adresse. Melde dich mit Google an.', ja: 'このメールアドレスのアカウントはすでに存在します。Google でログインしてください。'
  },
  bad_login: { es: 'Email o contraseña incorrectos.', en: 'Incorrect email or password.', it: 'Email o password errate.', ca: 'Correu o contrasenya incorrectes.', pt: 'Email ou palavra-passe incorretos.', de: 'E-Mail-Adresse oder Passwort falsch.', ja: 'メールアドレスまたはパスワードが正しくありません。' },
  bad_login_google: {
    es: 'Email o contraseña incorrectos. Esta cuenta entra con Google.', en: 'Incorrect email or password. This account signs in with Google.', it: 'Email o password errate. Questo account accede con Google.',
    ca: 'Correu o contrasenya incorrectes. Aquest compte entra amb Google.', pt: 'Email ou palavra-passe incorretos. Esta conta entra com o Google.', de: 'E-Mail-Adresse oder Passwort falsch. Dieses Konto meldet sich mit Google an.', ja: 'メールアドレスまたはパスワードが正しくありません。このアカウントは Google でログインします。'
  },
  google_off: { es: 'El inicio de sesión con Google no está configurado', en: 'Google sign-in is not configured', it: 'L’accesso con Google non è configurato', ca: 'L’inici de sessió amb Google no està configurat', pt: 'O início de sessão com o Google não está configurado', de: 'Die Anmeldung mit Google ist nicht eingerichtet', ja: 'Google ログインは設定されていません' },
  google_fail: {
    es: 'No se pudo completar el inicio de sesión con Google', en: 'Google sign-in could not be completed', it: 'Impossibile completare l’accesso con Google',
    ca: 'No s’ha pogut completar l’inici de sessió amb Google', pt: 'Não foi possível concluir o início de sessão com o Google', de: 'Die Anmeldung mit Google konnte nicht abgeschlossen werden', ja: 'Google でのログインを完了できませんでした'
  },

  // ---- editor ----
  edit_gone: {
    es: 'Esta fuente ya no se puede editar (caducó o se quitó)', en: 'This font can no longer be edited (it expired or was removed)', it: 'Questo font non è più modificabile (è scaduto o è stato rimosso)',
    ca: 'Aquesta font ja no es pot editar (ha caducat o s’ha tret)', pt: 'Esta fonte já não pode ser editada (expirou ou foi removida)', de: 'Diese Schrift kann nicht mehr bearbeitet werden (abgelaufen oder entfernt)', ja: 'このフォントは編集できなくなりました（期限切れまたは削除済み）'
  },
  edit_forbidden: { es: 'No tienes permiso para editar esta fuente', en: 'You are not allowed to edit this font', it: 'Non hai il permesso di modificare questo font', ca: 'No tens permís per editar aquesta font', pt: 'Não tem permissão para editar esta fonte', de: 'Du darfst diese Schrift nicht bearbeiten', ja: 'このフォントを編集する権限がありません' },
  too_many_previews: { es: 'Demasiadas vistas previas; espera un momento', en: 'Too many previews; wait a moment', it: 'Troppe anteprime; attendi un momento', ca: 'Massa previsualitzacions; espera un moment', pt: 'Demasiadas pré-visualizações; aguarde um momento', de: 'Zu viele Vorschauen; warte einen Moment', ja: 'プレビューが多すぎます。少し待ってください' },
  font_size: { es: 'La fuente debe pesar menos de 10 MB', en: 'The font must be smaller than 10 MB', it: 'Il font deve pesare meno di 10 MB', ca: 'La font ha de pesar menys de 10 MB', pt: 'A fonte deve ter menos de 10 MB', de: 'Die Schrift muss kleiner als 10 MB sein', ja: 'フォントは 10 MB 未満にしてください' },
  font_type: { es: 'Sube un archivo .ttf, .otf, .woff o .woff2', en: 'Upload a .ttf, .otf, .woff or .woff2 file', it: 'Carica un file .ttf, .otf, .woff o .woff2', ca: 'Puja un fitxer .ttf, .otf, .woff o .woff2', pt: 'Envie um ficheiro .ttf, .otf, .woff ou .woff2', de: 'Lade eine .ttf-, .otf-, .woff- oder .woff2-Datei hoch', ja: '.ttf・.otf・.woff・.woff2 ファイルをアップロードしてください' },
  apply_fail: { es: 'No se pudo aplicar el ajuste a esta fuente', en: 'The adjustment could not be applied to this font', it: 'Impossibile applicare la regolazione a questo font', ca: 'No s’ha pogut aplicar l’ajust a aquesta font', pt: 'Não foi possível aplicar o ajuste a esta fonte', de: 'Die Anpassung konnte nicht auf diese Schrift angewendet werden', ja: 'このフォントに調整を適用できませんでした' },
  interrupted: { es: 'El proceso se interrumpió; vuelve a subir la plantilla', en: 'The process was interrupted; upload the template again', it: 'Il processo si è interrotto; ricarica il modello', ca: 'El procés s’ha interromput; torna a pujar la plantilla', pt: 'O processo foi interrompido; envie o modelo novamente', de: 'Der Vorgang wurde unterbrochen; lade die Vorlage erneut hoch', ja: '処理が中断されました。テンプレートをもう一度アップロードしてください' },
  process_fail: { es: 'No se pudo procesar el archivo', en: 'The file could not be processed', it: 'Impossibile elaborare il file', ca: 'No s’ha pogut processar el fitxer', pt: 'Não foi possível processar o ficheiro', de: 'Die Datei konnte nicht verarbeitet werden', ja: 'ファイルを処理できませんでした' },
  wait_processing: { es: 'Espera a que termine de procesarse', en: 'Wait until processing has finished', it: 'Attendi che finisca l’elaborazione', ca: 'Espera que acabi de processar-se', pt: 'Aguarde até terminar o processamento', de: 'Warte, bis die Verarbeitung abgeschlossen ist', ja: '処理が終わるまでお待ちください' },
  format_invalid: { es: 'Formato no válido', en: 'Invalid format', it: 'Formato non valido', ca: 'Format no vàlid', pt: 'Formato inválido', de: 'Ungültiges Format', ja: '形式が無効です' },
  cannot_save: { es: 'Esta fuente no se puede guardar; descárgala', en: 'This font cannot be saved; download it instead', it: 'Questo font non può essere salvato; scaricalo', ca: 'Aquesta font no es pot desar; baixa-la', pt: 'Esta fonte não pode ser guardada; descarregue-a', de: 'Diese Schrift kann nicht gespeichert werden; lade sie herunter', ja: 'このフォントは保存できません。ダウンロードしてください' },
  font_gone: { es: 'La fuente ya no existe', en: 'The font no longer exists', it: 'Il font non esiste più', ca: 'La font ja no existeix', pt: 'A fonte já não existe', de: 'Die Schrift existiert nicht mehr', ja: 'フォントはもう存在しません' },
  addon_size: { es: 'El archivo debe pesar menos de 25 MB', en: 'The file must be smaller than 25 MB', it: 'Il file deve pesare meno di 25 MB', ca: 'El fitxer ha de pesar menys de 25 MB', pt: 'O ficheiro deve ter menos de 25 MB', de: 'Die Datei muss kleiner als 25 MB sein', ja: 'ファイルは 25 MB 未満にしてください' },

  lig_type: { es: 'Sube una imagen (PNG o JPG) o un PDF de la plantilla de ligaduras', en: 'Upload an image (PNG or JPG) or a PDF of the ligature template', it: 'Carica un’immagine (PNG o JPG) o un PDF del modello delle legature', ca: 'Puja una imatge (PNG o JPG) o un PDF de la plantilla de lligadures', pt: 'Envie uma imagem (PNG ou JPG) ou um PDF do modelo de ligaduras', de: 'Lade ein Bild (PNG oder JPG) oder ein PDF der Ligaturenvorlage hoch', ja: '合字テンプレートの画像（PNG または JPG）か PDF をアップロードしてください' },
  cur_type: { es: 'Sube una imagen (PNG o JPG) o un PDF de la plantilla de cursiva', en: 'Upload an image (PNG or JPG) or a PDF of the script template', it: 'Carica un’immagine (PNG o JPG) o un PDF del modello del corsivo', ca: 'Puja una imatge (PNG o JPG) o un PDF de la plantilla de cursiva', pt: 'Envie uma imagem (PNG ou JPG) ou um PDF do modelo de cursiva', de: 'Lade ein Bild (PNG oder JPG) oder ein PDF der Schreibschriftvorlage hoch', ja: '筆記体テンプレートの画像（PNG または JPG）か PDF をアップロードしてください' },
  lig_only_generated: { es: 'Las ligaduras solo se pueden añadir a fuentes creadas en OwnFonts', en: 'Ligatures can only be added to fonts created with OwnFonts', it: 'Le legature si possono aggiungere solo ai font creati con OwnFonts', ca: 'Les lligadures només es poden afegir a fonts creades amb OwnFonts', pt: 'As ligaduras só podem ser adicionadas a fontes criadas no OwnFonts', de: 'Ligaturen können nur Schriften hinzugefügt werden, die mit OwnFonts erstellt wurden', ja: '合字は OwnFonts で作成したフォントにのみ追加できます' },
  cur_only_generated: { es: 'Las letras enlazadas solo se pueden añadir a fuentes creadas en OwnFonts', en: 'Joined letters can only be added to fonts created with OwnFonts', it: 'Le lettere legate si possono aggiungere solo ai font creati con OwnFonts', ca: 'Les lletres enllaçades només es poden afegir a fonts creades amb OwnFonts', pt: 'As letras ligadas só podem ser adicionadas a fontes criadas no OwnFonts', de: 'Verbundene Buchstaben können nur Schriften hinzugefügt werden, die mit OwnFonts erstellt wurden', ja: '連結文字は OwnFonts で作成したフォントにのみ追加できます' },
  lig_busy: { es: 'Ya se está procesando la plantilla de ligaduras de esta fuente', en: 'The ligature template for this font is already being processed', it: 'Il modello delle legature di questo font è già in elaborazione', ca: 'Ja s’està processant la plantilla de lligadures d’aquesta font', pt: 'O modelo de ligaduras desta fonte já está a ser processado', de: 'Die Ligaturenvorlage dieser Schrift wird bereits verarbeitet', ja: 'このフォントの合字テンプレートはすでに処理中です' },
  cur_busy: { es: 'Ya se está procesando la plantilla de cursiva de esta fuente', en: 'The script template for this font is already being processed', it: 'Il modello del corsivo di questo font è già in elaborazione', ca: 'Ja s’està processant la plantilla de cursiva d’aquesta font', pt: 'O modelo de cursiva desta fonte já está a ser processado', de: 'Die Schreibschriftvorlage dieser Schrift wird bereits verarbeitet', ja: 'このフォントの筆記体テンプレートはすでに処理中です' },
  lig_mismatch: { es: 'La imagen no parece la plantilla de ligaduras. Sube la página completa y bien iluminada.', en: 'The image does not look like the ligature template. Upload the whole page, well lit.', it: 'L’immagine non sembra il modello delle legature. Carica la pagina intera e ben illuminata.', ca: 'La imatge no sembla la plantilla de lligadures. Puja la pàgina completa i ben il·luminada.', pt: 'A imagem não parece o modelo de ligaduras. Envie a página completa e bem iluminada.', de: 'Das Bild sieht nicht wie die Ligaturenvorlage aus. Lade die ganze Seite gut beleuchtet hoch.', ja: '画像が合字テンプレートではないようです。ページ全体を明るく撮影してアップロードしてください。' },
  cur_mismatch: { es: 'La imagen no parece la plantilla de cursiva. Sube la página completa y bien iluminada.', en: 'The image does not look like the script template. Upload the whole page, well lit.', it: 'L’immagine non sembra il modello del corsivo. Carica la pagina intera e ben illuminata.', ca: 'La imatge no sembla la plantilla de cursiva. Puja la pàgina completa i ben il·luminada.', pt: 'A imagem não parece o modelo de cursiva. Envie a página completa e bem iluminada.', de: 'Das Bild sieht nicht wie die Schreibschriftvorlage aus. Lade die ganze Seite gut beleuchtet hoch.', ja: '画像が筆記体テンプレートではないようです。ページ全体を明るく撮影してアップロードしてください。' },
  lig_none: { es: 'No se encontraron ligaduras dibujadas en la plantilla.', en: 'No drawn ligatures were found in the template.', it: 'Nel modello non sono state trovate legature disegnate.', ca: 'No s’han trobat lligadures dibuixades a la plantilla.', pt: 'Não foram encontradas ligaduras desenhadas no modelo.', de: 'In der Vorlage wurden keine gezeichneten Ligaturen gefunden.', ja: 'テンプレートに書かれた合字が見つかりませんでした。' },
  cur_none: { es: 'No se encontraron letras enlazadas dibujadas en la plantilla.', en: 'No drawn joined letters were found in the template.', it: 'Nel modello non sono state trovate lettere legate disegnate.', ca: 'No s’han trobat lletres enllaçades dibuixades a la plantilla.', pt: 'Não foram encontradas letras ligadas desenhadas no modelo.', de: 'In der Vorlage wurden keine gezeichneten verbundenen Buchstaben gefunden.', ja: 'テンプレートに書かれた連結文字が見つかりませんでした。' },
  lig_align: { es: 'No se pudo alinear la imagen con la plantilla de ligaduras. Comprueba que se vean las cuatro marcas de las esquinas.', en: 'The image could not be aligned with the ligature template. Check that all four corner marks are visible.', it: 'Impossibile allineare l’immagine al modello delle legature. Verifica che si vedano i quattro segni degli angoli.', ca: 'No s’ha pogut alinear la imatge amb la plantilla de lligadures. Comprova que es vegin les quatre marques de les cantonades.', pt: 'Não foi possível alinhar a imagem com o modelo de ligaduras. Verifique se as quatro marcas dos cantos estão visíveis.', de: 'Das Bild konnte nicht an der Ligaturenvorlage ausgerichtet werden. Prüfe, ob alle vier Eckmarken sichtbar sind.', ja: '画像を合字テンプレートに合わせられませんでした。四隅のマークが見えているか確認してください。' },
  cur_align: { es: 'No se pudo alinear la imagen con la plantilla de cursiva. Comprueba que se vean las cuatro marcas de las esquinas.', en: 'The image could not be aligned with the script template. Check that all four corner marks are visible.', it: 'Impossibile allineare l’immagine al modello del corsivo. Verifica che si vedano i quattro segni degli angoli.', ca: 'No s’ha pogut alinear la imatge amb la plantilla de cursiva. Comprova que es vegin les quatre marques de les cantonades.', pt: 'Não foi possível alinhar a imagem com o modelo de cursiva. Verifique se as quatro marcas dos cantos estão visíveis.', de: 'Das Bild konnte nicht an der Schreibschriftvorlage ausgerichtet werden. Prüfe, ob alle vier Eckmarken sichtbar sind.', ja: '画像を筆記体テンプレートに合わせられませんでした。四隅のマークが見えているか確認してください。' },
  lig_read: { es: 'No se pudieron leer las ligaduras de la imagen. Vuelve a intentarlo con un escaneo más nítido.', en: 'The ligatures could not be read from the image. Try again with a sharper scan.', it: 'Impossibile leggere le legature dall’immagine. Riprova con una scansione più nitida.', ca: 'No s’han pogut llegir les lligadures de la imatge. Torna-ho a provar amb un escaneig més nítid.', pt: 'Não foi possível ler as ligaduras da imagem. Tente novamente com uma digitalização mais nítida.', de: 'Die Ligaturen konnten nicht aus dem Bild gelesen werden. Versuche es mit einem schärferen Scan.', ja: '画像から合字を読み取れませんでした。より鮮明なスキャンでもう一度お試しください。' },
  cur_read: { es: 'No se pudieron leer las letras enlazadas de la imagen. Vuelve a intentarlo con un escaneo más nítido.', en: 'The joined letters could not be read from the image. Try again with a sharper scan.', it: 'Impossibile leggere le lettere legate dall’immagine. Riprova con una scansione più nitida.', ca: 'No s’han pogut llegir les lletres enllaçades de la imatge. Torna-ho a provar amb un escaneig més nítid.', pt: 'Não foi possível ler as letras ligadas da imagem. Tente novamente com uma digitalização mais nítida.', de: 'Die verbundenen Buchstaben konnten nicht aus dem Bild gelesen werden. Versuche es mit einem schärferen Scan.', ja: '画像から連結文字を読み取れませんでした。より鮮明なスキャンでもう一度お試しください。' },
  rt_mismatch: { es: 'La página {page} no corresponde a la plantilla elegida. Comprueba la plantilla y el orden de las páginas.', en: 'Page {page} does not match the chosen template. Check the template and the order of the pages.', it: 'La pagina {page} non corrisponde al modello scelto. Controlla il modello e l’ordine delle pagine.', ca: 'La pàgina {page} no correspon a la plantilla triada. Comprova la plantilla i l’ordre de les pàgines.', pt: 'A página {page} não corresponde ao modelo escolhido. Verifique o modelo e a ordem das páginas.', de: 'Seite {page} passt nicht zur gewählten Vorlage. Prüfe die Vorlage und die Reihenfolge der Seiten.', ja: '{page} ページ目が選んだテンプレートと一致しません。テンプレートとページの順番を確認してください。' },
  rt_align: { es: 'No se pudo alinear la página {page} con la plantilla. Comprueba que se vean las cuatro marcas de las esquinas.', en: 'Page {page} could not be aligned with the template. Check that all four corner marks are visible.', it: 'Impossibile allineare la pagina {page} al modello. Verifica che si vedano i quattro segni degli angoli.', ca: 'No s’ha pogut alinear la pàgina {page} amb la plantilla. Comprova que es vegin les quatre marques de les cantonades.', pt: 'Não foi possível alinhar a página {page} com o modelo. Verifique se as quatro marcas dos cantos estão visíveis.', de: 'Seite {page} konnte nicht an der Vorlage ausgerichtet werden. Prüfe, ob alle vier Eckmarken sichtbar sind.', ja: '{page} ページ目をテンプレートに合わせられませんでした。四隅のマークが見えているか確認してください。' },
  rt_read: { es: 'No se pudieron leer las letras de la imagen. Vuelve a intentarlo con un escaneo más nítido.', en: 'The letters could not be read from the image. Try again with a sharper scan.', it: 'Impossibile leggere le lettere dall’immagine. Riprova con una scansione più nitida.', ca: 'No s’han pogut llegir les lletres de la imatge. Torna-ho a provar amb un escaneig més nítid.', pt: 'Não foi possível ler as letras da imagem. Tente novamente com uma digitalização mais nítida.', de: 'Die Buchstaben konnten nicht aus dem Bild gelesen werden. Versuche es mit einem schärferen Scan.', ja: '画像から文字を読み取れませんでした。より鮮明なスキャンでもう一度お試しください。' },
  rt_none: { es: 'No se encontró dibujada ninguna de las letras elegidas en su casilla.', en: 'None of the chosen letters was found drawn in its box.', it: 'Nessuna delle lettere scelte è stata trovata disegnata nella sua casella.', ca: 'No s’ha trobat dibuixada cap de les lletres triades a la seva casella.', pt: 'Nenhuma das letras escolhidas foi encontrada desenhada na sua casa.', de: 'Keiner der gewählten Buchstaben wurde in seinem Feld gezeichnet gefunden.', ja: '選んだ文字がどれもマスの中に書かれていませんでした。' },
  rt_type: { es: 'Sube imágenes (PNG o JPG) o un PDF de la plantilla', en: 'Upload images (PNG or JPG) or a PDF of the template', it: 'Carica immagini (PNG o JPG) o un PDF del modello', ca: 'Puja imatges (PNG o JPG) o un PDF de la plantilla', pt: 'Envie imagens (PNG ou JPG) ou um PDF do modelo', de: 'Lade Bilder (PNG oder JPG) oder ein PDF der Vorlage hoch', ja: 'テンプレートの画像（PNG または JPG）か PDF をアップロードしてください' },
  rt_only_generated: { es: 'Solo se pueden reemplazar letras de fuentes creadas en OwnFonts', en: 'Letters can only be replaced in fonts created with OwnFonts', it: 'Si possono sostituire solo lettere di font creati con OwnFonts', ca: 'Només es poden substituir lletres de fonts creades a OwnFonts', pt: 'Só é possível substituir letras de fontes criadas no OwnFonts', de: 'Buchstaben lassen sich nur in Schriften ersetzen, die mit OwnFonts erstellt wurden', ja: '文字を置き換えられるのは OwnFonts で作ったフォントだけです' },
  rt_chars: { es: 'Escribe al menos una letra que esté en la plantilla elegida', en: 'Type at least one letter that is in the chosen template', it: 'Scrivi almeno una lettera presente nel modello scelto', ca: 'Escriu almenys una lletra que sigui a la plantilla triada', pt: 'Escreva pelo menos uma letra que esteja no modelo escolhido', de: 'Gib mindestens einen Buchstaben ein, der in der gewählten Vorlage vorkommt', ja: '選んだテンプレートにある文字を 1 つ以上入力してください' },
  rt_pages: { es: 'Sube estas páginas de la plantilla, en este orden: {pages}', en: 'Upload these pages of the template, in this order: {pages}', it: 'Carica queste pagine del modello, in quest’ordine: {pages}', ca: 'Puja aquestes pàgines de la plantilla, en aquest ordre: {pages}', pt: 'Envie estas páginas do modelo, por esta ordem: {pages}', de: 'Lade diese Seiten der Vorlage in dieser Reihenfolge hoch: {pages}', ja: 'テンプレートの次のページをこの順番でアップロードしてください: {pages}' },
  rt_busy: { es: 'Ya se están reemplazando letras de esta fuente', en: 'Letters of this font are already being replaced', it: 'Le lettere di questo font sono già in fase di sostituzione', ca: 'Ja s’estan substituint lletres d’aquesta font', pt: 'Já estão a ser substituídas letras desta fonte', de: 'Buchstaben dieser Schrift werden bereits ersetzt', ja: 'このフォントの文字はすでに置き換え中です' },
};
