"""French text for every English string passed to i18n.t(). tests/test_i18n.py fails if one is missing."""

FR: dict[str, str] = {
    'Locked after a period of no activity. Open text was cleared for privacy.':
        ("Verrouillé après une période d'inactivité. Le texte ouvert a été effacé pour protéger la "
         "confidentialité."),
    'Use at least two of {keys} with a letter, number or F-key, so it does not clash with other apps.':
        ("Utilisez au moins deux touches parmi {keys} avec une lettre, un chiffre ou une touche F, pour éviter les "
         "conflits avec d'autres applications."),
    'macOS did not accept {name} (error {err}).':
        "macOS n'a pas accepté {name} (erreur {err}).",
    ' and {n} more':
        ' et {n} autres',
    ('\n<h3>Using Encryptra</h3>\n<p><b>Hide details.</b> Paste a case note or open a Word, Excel, CSV or text '
     'file. Names, phone numbers,\nplaces and ID numbers are highlighted and listed on the right. Untick anything '
     'that is safe, select missed\nwords and choose <i>Hide Selected Text</i>. Then choose <i>Copy Safe '
     "Version</i> and paste it into your AI tool.</p>\n<p><b>Restore details.</b> Paste the AI's reply. Codes such "
     'as [PERSON_1] are replaced with the real details,\non this computer only.</p>\n<p><b>Protect files.</b> Drop '
     'any file to encrypt it. PDFs can instead be locked with a password that opens in\nany PDF reader. Drop a '
     'protected file to open it again. Each file gets its own key.</p>\n<p><b>Safe photos.</b> Open a photo to '
     'remove the hidden details phones record, such as where it was taken. Drag\nacross faces, name tags or signs '
     'to blur them, then save a safe copy.</p>\n<p><b>Shortcuts in other apps.</b> Copy text anywhere and press '
     'your Hide shortcut. A small window shows the\ntext. Choose <i>Hide Details</i>, check what was found, then '
     "choose <i>Copy Safe Version</i>.\nCopy the AI's reply and press your Restore shortcut to fill the real\n"
     'details back in. Choose the keys in Settings.</p>\n<p><b>Keys.</b> Find any key by file name. To let a '
     'colleague open a file, send the file and, separately,\nits key or password. Set a delete date so that a key '
     'is destroyed when it is no longer needed.</p>\n<p><b>Keep your keys safe.</b> Back them up from Settings. '
     'Without your master password or a backup,\nprotected files cannot be opened.</p>\n'):
        ('\n<h3>Utiliser Encryptra</h3>\n<p><b>Masquer les informations.</b> Collez une note de suivi ou ouvrez un '
         "fichier Word, Excel, CSV ou texte. Les noms, numéros de téléphone, lieux et numéros d'identité sont "
         'surlignés et listés à droite. Décochez ce qui peut être partagé, sélectionnez les mots oubliés et '
         'choisissez <i>Masquer le texte sélectionné</i>. Choisissez ensuite <i>Copier la version sécurisée</i> et '
         "collez-la dans votre outil d'IA.</p>\n<p><b>Restaurer les informations.</b> Collez la réponse de l'IA. "
         'Les codes comme [PERSON_1] sont remplacés par les vraies informations, sur cet ordinateur '
         "uniquement.</p>\n<p><b>Protéger des fichiers.</b> Déposez n'importe quel fichier pour le chiffrer. Les "
         "PDF peuvent aussi être verrouillés par un mot de passe qui s'ouvre dans n'importe quel lecteur PDF. "
         'Déposez un fichier protégé pour le rouvrir. Chaque fichier a sa propre clé.</p>\n<p><b>Photos '
         'sécurisées.</b> Ouvrez une photo pour retirer les informations cachées que les téléphones enregistrent, '
         'comme le lieu de la prise de vue. Faites glisser la souris sur les visages, badges ou panneaux pour les '
         'flouter, puis enregistrez une copie sécurisée.</p>\n<p><b>Raccourcis dans les autres applications.</b> '
         "Copiez du texte n'importe où et appuyez sur votre raccourci Masquer. Une petite fenêtre affiche le "
         'texte. Choisissez <i>Masquer les informations</i>, vérifiez ce qui a été trouvé, puis choisissez '
         "<i>Copier la version sécurisée</i>. Copiez la réponse de l'IA et appuyez sur votre raccourci Restaurer "
         'pour remettre les vraies informations. Choisissez les touches dans les Paramètres.</p>\n<p><b>Clés.</b> '
         "Retrouvez une clé par nom de fichier. Pour permettre à un collègue d'ouvrir un fichier, envoyez-lui le "
         "fichier et, séparément, sa clé ou son mot de passe. Fixez une date de suppression pour qu'une clé soit "
         "détruite quand elle n'est plus utile.</p>\n<p><b>Gardez vos clés en sécurité.</b> Sauvegardez-les depuis "
         'les Paramètres. Sans votre mot de passe principal ni sauvegarde, les fichiers protégés ne peuvent pas '
         'être ouverts.</p>\n'),
    ', 1 area blurred':
        ', 1 zone floutée',
    ', {n} areas blurred':
        ', {n} zones floutées',
    'Column {n}':
        'Colonne {n}',
    ' (locked)':
        ' (verrouillé)',
    ' (unlocked)':
        ' (déverrouillé)',
    'Note for the AI: the codes in square brackets stand in for private details. In your reply, keep every code '
    'exactly as written, brackets included, and do not guess what they stand for.':
        "Note pour l'IA : les codes entre crochets remplacent des informations privées. Dans votre réponse, gardez "
        "chaque code exactement tel quel, crochets compris, et n'essayez pas de deviner ce qu'il remplace.",
    ' (restored)':
        ' (restauré)',
    ' (safe)':
        ' (sécurisé)',
    ' Ask the AI to keep codes such as [PERSON_1] exactly as written in its reply.':
        " Demandez à l'IA de garder les codes comme [PERSON_1] tels quels dans sa réponse.",
    ' Keep the note at the top: it tells the AI to leave the codes alone.':
        " Gardez la note en haut : elle demande à l'IA de ne pas toucher aux codes.",
    ' and ':
        ' et ',
    ' days':
        ' jours',
    ' minutes':
        ' minutes',
    ' · {items} left visible: check before sharing':
        ' · {items} encore visible(s) : vérifiez avant de partager',
    '&About {app}':
        "À &propos d'{app}",
    '&Back Up Keys…':
        '&Sauvegarder les clés…',
    '&Copy':
        '&Copier',
    '&Edit':
        '&Édition',
    '&File':
        '&Fichier',
    '&Help':
        '&Aide',
    '&Import Key…':
        '&Importer une clé…',
    '&Keys':
        '&Clés',
    '&Lock Now':
        '&Verrouiller maintenant',
    '&Open File to Hide Details…':
        '&Ouvrir un fichier pour masquer les informations…',
    '&Paste':
        'C&oller',
    '&Protect Files…':
        '&Protéger des fichiers…',
    '&Quit':
        '&Quitter',
    '&Redo':
        '&Rétablir',
    '&Save Safe File…':
        '&Enregistrer le fichier sécurisé…',
    '&Undo':
        '&Annuler',
    '&View':
        '&Affichage',
    '1 detail':
        '1 information',
    '1 detail filled back in.':
        '1 information remise en place.',
    '1 detail restored.':
        '1 information restaurée.',
    '1 detail will be hidden.':
        '1 information sera masquée.',
    '1 detail will be hidden{note}':
        '1 information sera masquée{note}',
    '1 identifying description':
        '1 description identifiante',
    ('1 of {total} rows is the only one, or one of very few, with its mix of {columns}. Someone who knows the '
     'community could still tell who it is. Hide one of these columns, or group the values (for example ages '
     '30–39) before sharing.'):
        ("1 ligne sur {total} est la seule, ou l'une des rares, à avoir cette combinaison de {columns}. Quelqu'un "
         "qui connaît la communauté pourrait encore savoir de qui il s'agit. Masquez l'une de ces colonnes, ou "
         'regroupez les valeurs (par exemple les âges 30–39) avant de partager.'),
    '1 protected topic':
        '1 sujet protégé',
    '1 unticked item will stay visible: check it first.':
        "1 élément décoché restera visible : vérifiez-le d'abord.",
    '<a href="#">Forgot your password? Start again</a>':
        '<a href="#">Mot de passe oublié ? Recommencer</a>',
    '<b>Always hide these words</b>':
        '<b>Toujours masquer ces mots</b>',
    '<b>Backup</b>':
        '<b>Sauvegarde</b>',
    '<b>Delete keys automatically</b>':
        '<b>Supprimer les clés automatiquement</b>',
    '<b>Found details</b>':
        '<b>Informations trouvées</b>',
    '<b>Hide details without opening the app</b>':
        "<b>Masquer des informations sans ouvrir l'application</b>",
    '<b>Look for</b>':
        '<b>Rechercher</b>',
    '<b>Master password</b>':
        '<b>Mot de passe principal</b>',
    '<b>Never hide these words</b>':
        '<b>Ne jamais masquer ces mots</b>',
    '<b>Save protected and opened files</b>':
        '<b>Enregistrer les fichiers protégés et ouverts</b>',
    ('<b>Save this password somewhere safe before you continue.</b> Use a password manager, or write it down and '
     'keep it locked away. It cannot be reset or recovered: the app works fully offline, so there is no account, '
     'email or helpdesk that can get it back. If it is lost, every file and text it protects can never be opened '
     'again. You can change it later in Settings, but only by entering this one.'):
        ('<b>Notez ce mot de passe en lieu sûr avant de continuer.</b> Utilisez un gestionnaire de mots de passe, '
         "ou écrivez-le et gardez-le sous clé. Il ne peut être ni réinitialisé ni récupéré : l'application "
         "fonctionne entièrement hors ligne, il n'y a donc aucun compte, e-mail ou support qui puisse le "
         "retrouver. S'il est perdu, aucun des fichiers et textes qu'il protège ne pourra plus jamais être ouvert. "
         'Vous pourrez le changer plus tard dans les Paramètres, mais seulement en saisissant celui-ci.'),
    '<b>Which columns hold personal details?</b>':
        '<b>Quelles colonnes contiennent des données personnelles ?</b>',
    ('<h3>{app}</h3><p>{tagline}</p><p>Version {version}</p><p>Hide personal details before using AI tools, and '
     'protect files with their own keys. Everything happens on this computer.</p><p>Free for everyone, including '
     'non-profit organisations. Open source under the GNU General Public License v3.<br>© 2026 Israel Isiaka</p>'):
        ('<h3>{app}</h3><p>{tagline}</p><p>Version {version}</p><p>Masquez les données personnelles avant '
         "d'utiliser des outils d'IA, et protégez vos fichiers avec leur propre clé. Tout se passe sur cet "
         'ordinateur.</p><p>Gratuit pour tous, y compris les organisations à but non lucratif. Logiciel libre sous '
         'licence GNU General Public License v3.<br>© 2026 Israel Isiaka</p>'),
    ('A backup holds every key, still locked by your master password. Keep one on a USB drive or another safe '
     'place. Without it, a broken computer means lost files.'):
        ('Une sauvegarde contient toutes les clés, toujours verrouillées par votre mot de passe principal. '
         'Gardez-en une sur une clé USB ou dans un autre endroit sûr. Sans elle, un ordinateur en panne signifie '
         'des fichiers perdus.'),
    'About {app}':
        "À propos d'{app}",
    'Added by you':
        'Ajouté par vous',
    'Addresses and locations':
        'Adresses et lieux',
    'Age':
        'Âge',
    'Another app already uses {name}. Choose a different shortcut.':
        'Une autre application utilise déjà {name}. Choisissez un autre raccourci.',
    'Back':
        'Retour',
    'Back Up Keys':
        'Sauvegarder les clés',
    'Back Up Keys…':
        'Sauvegarder les clés…',
    'Backup Failed':
        'Échec de la sauvegarde',
    'Backup Saved':
        'Sauvegarde enregistrée',
    'Bank account':
        'Compte bancaire',
    'Bank account (NUBAN)':
        'Compte bancaire (NUBAN)',
    'Bank accounts':
        'Comptes bancaires',
    'Belgian national number':
        'Numéro national belge',
    'Biometric or genetic':
        'Biométrique ou génétique',
    'CSV file (*.csv);;Excel workbook (*.xlsx)':
        'Fichier CSV (*.csv);;Classeur Excel (*.xlsx)',
    'Cancel':
        'Annuler',
    'Card number':
        'Numéro de carte',
    'Change Columns…':
        'Modifier les colonnes…',
    'Change Master Password':
        'Changer le mot de passe principal',
    'Change Master Password…':
        'Changer le mot de passe principal…',
    'Choose Another Shortcut':
        'Choisissez un autre raccourci',
    'Choose Another…':
        'En choisir un autre…',
    'Choose Files to Protect or Open':
        'Choisir les fichiers à protéger ou à ouvrir',
    'Choose Files…':
        'Choisir des fichiers…',
    'Choose File…':
        'Choisir un fichier…',
    'Choose Folder':
        'Choisir un dossier',
    'Choose Photo':
        'Choisir une photo',
    'Choose Photo…':
        'Choisir une photo…',
    'Choose a .encryptrakey file, or paste a key that starts with ENCRYPTRA1.':
        'Choisissez un fichier .encryptrakey, ou collez une clé qui commence par ENCRYPTRA1.',
    'Choose a Sheet':
        'Choisir une feuille',
    'Choose another one in Settings › Shortcuts.':
        'Choisissez-en un autre dans Paramètres › Raccourcis.',
    'Choose two different shortcuts.':
        'Choisissez deux raccourcis différents.',
    'Choose when this key is destroyed for good.':
        'Choisissez quand cette clé sera détruite définitivement.',
    'Choose your language':
        'Choisissez votre langue',
    'Choose…':
        'Choisir…',
    'Clear':
        'Effacer',
    ('Click a box and press the keys you want. Use at least two of {mods} with a letter, so the shortcut does not '
     'take keys from other apps. Clear a box to turn that shortcut off.'):
        ('Cliquez dans une case et appuyez sur les touches voulues. Utilisez au moins deux touches parmi {mods} '
         "avec une lettre, pour que le raccourci ne prenne pas les touches d'autres applications. Videz une case "
         'pour désactiver ce raccourci.'),
    'Close':
        'Fermer',
    'Close and reopen Encryptra to see it in English.':
        "Fermez et rouvrez Encryptra pour l'afficher en français.",
    'Column':
        'Colonne',
    'Columns in {file_name}':
        'Colonnes de {file_name}',
    'Command, Control, Option or Shift':
        'Commande, Contrôle, Option ou Maj',
    'Common first name':
        'Prénom courant',
    'Continue':
        'Continuer',
    'Copied':
        'Copié',
    'Copied for {seconds} seconds. Send it separately from the file, for example by phone or SMS.':
        'Copié pour {seconds} secondes. Envoyez-le séparément du fichier, par exemple par téléphone ou SMS.',
    'Copied. It is removed from the clipboard after {seconds} seconds.':
        'Copié. Il sera retiré du presse-papiers après {seconds} secondes.',
    'Copy':
        'Copier',
    'Copy Key':
        'Copier la clé',
    'Copy Password':
        'Copier le mot de passe',
    'Copy Real Version':
        'Copier la vraie version',
    'Copy Safe Version':
        'Copier la version sécurisée',
    ('Copy text in Word, email or a browser and press your Hide shortcut. A small window shows the text. Choose '
     "<i>Hide Details</i>, check what was found, then <i>Copy Safe Version</i>. Copy the AI's reply and press your "
     'Restore shortcut to fill the details back in.<br><br>Choose the keys in Settings. You can take this tour '
     'again from the Help menu.'):
        ('Copiez du texte dans Word, un e-mail ou un navigateur et appuyez sur votre raccourci Masquer. Une petite '
         'fenêtre affiche le texte. Choisissez <i>Masquer les informations</i>, vérifiez ce qui a été trouvé, puis '
         "<i>Copier la version sécurisée</i>. Copiez la réponse de l'IA et appuyez sur votre raccourci Restaurer "
         'pour remettre les informations.<br><br>Choisissez les touches dans les Paramètres. Vous pouvez refaire '
         'cette visite depuis le menu Aide.'),
    ('Copy text in any app, such as Word, email or a browser, then press a shortcut. A small window shows what '
     "will be hidden and copies the safe version for you to paste into your AI tool. Copy the AI's reply and press "
     'the other shortcut to fill the real details back in. The app never reads what you type or what is on your '
     'screen.'):
        ("Copiez du texte dans n'importe quelle application, comme Word, un e-mail ou un navigateur, puis appuyez "
         'sur un raccourci. Une petite fenêtre montre ce qui sera masqué et copie la version sécurisée, à coller '
         "dans votre outil d'IA. Copiez la réponse de l'IA et appuyez sur l'autre raccourci pour remettre les "
         "vraies informations. L'application ne lit jamais ce que vous tapez ni ce qui est à l'écran."),
    'Could Not Export Key':
        "Impossible d'exporter la clé",
    'Could Not Open File':
        "Impossible d'ouvrir le fichier",
    'Could Not Read Key':
        'Impossible de lire la clé',
    'Could Not Save':
        "Impossible d'enregistrer",
    'Countries, states and regions':
        'Pays, États et régions',
    'Country, state or region':
        'Pays, État ou région',
    'Create Password':
        'Créer le mot de passe',
    'Create a master password. It locks the keys for every file you protect and every text you hide.':
        ('Créez un mot de passe principal. Il verrouille les clés de chaque fichier que vous protégez et de chaque '
         'texte que vous masquez.'),
    'Created':
        'Créée le',
    'Criminal record':
        'Casier judiciaire',
    'Crypto wallet':
        'Portefeuille crypto',
    'Ctrl, Alt or Shift':
        'Ctrl, Alt ou Maj',
    'Cu&t':
        'Co&uper',
    'Current password:':
        'Mot de passe actuel :',
    'Date':
        'Date',
    'Dates':
        'Dates',
    'Delete Key':
        'Supprimer la clé',
    'Delete on':
        'Suppression le',
    'Delete the key for {label}?\n\n{consequence}':
        'Supprimer la clé de {label} ?\n\n{consequence}',
    'Deleted the key for {label}.':
        'Clé de {label} supprimée.',
    'Delete…':
        'Supprimer…',
    'Descriptions that point to one person':
        'Descriptions qui désignent une personne',
    'Destroy the key for {label} in how many days?\n\n{consequence} Enter 0 to keep it until you delete it.':
        ("Détruire la clé de {label} dans combien de jours ?\n\n{consequence} Saisissez 0 pour la garder jusqu'à "
         'ce que vous la supprimiez.'),
    'Detail':
        'Information',
    'Details found':
        'Informations trouvées',
    'Details found. Untick anything that is safe to share.':
        'Informations trouvées. Décochez ce qui peut être partagé sans risque.',
    'Device MAC address':
        "Adresse MAC d'appareil",
    "Don't show this again":
        'Ne plus afficher',
    ('Drag across each face, name tag, house number or sign that could identify someone. Hidden details such as '
     'the camera, date and location are always removed.'):
        ('Faites glisser la souris sur chaque visage, badge, numéro de maison ou panneau qui pourrait identifier '
         "quelqu'un. Les informations cachées comme l'appareil, la date et le lieu sont toujours retirées."),
    "Driver's licence":
        'Permis de conduire',
    'Drop a photo here':
        'Déposez une photo ici',
    ('Drop any file to encrypt it with its own key. PDFs can instead be locked with a password that opens in any '
     'PDF reader. Drop a protected file to open it again.'):
        ("Déposez n'importe quel fichier pour le chiffrer avec sa propre clé. Les PDF peuvent aussi être "
         "verrouillés par un mot de passe qui s'ouvre dans n'importe quel lecteur PDF. Déposez un fichier protégé "
         'pour le rouvrir.'),
    'Drop files here':
        'Déposez des fichiers ici',
    'E&xit':
        '&Quitter',
    'EU VAT number':
        'Numéro de TVA européen',
    'Email':
        'E-mail',
    'Email address':
        'Adresse e-mail',
    'Email addresses':
        'Adresses e-mail',
    'Encrypt (opens only with this app)':
        "Chiffrer (ne s'ouvre qu'avec cette application)",
    ('Encrypt any file, lock PDFs with a password, or open files you protected. Each file gets its own key, kept '
     "in Keys under the file's name."):
        ("Chiffrez n'importe quel fichier, verrouillez des PDF par mot de passe, ou ouvrez des fichiers que vous "
         'avez protégés. Chaque fichier a sa propre clé, rangée dans Clés sous le nom du fichier.'),
    'Encrypted':
        'Chiffré',
    'Encrypted file':
        'Fichier chiffré',
    'Encryptra is not set up yet. Open it and create a master password first.':
        "Encryptra n'est pas encore configuré. Ouvrez-le et créez d'abord un mot de passe principal.",
    'Encryptra key (*.encryptrakey);;All files (*)':
        'Clé Encryptra (*.encryptrakey);;Tous les fichiers (*)',
    'Enter the password for {name}.':
        'Saisissez le mot de passe de {name}.',
    'Enter your master password to open your keys.':
        'Saisissez votre mot de passe principal pour ouvrir vos clés.',
    'Ethnic origin':
        'Origine ethnique',
    ('Every protected file and hidden text has a key, kept here and locked by your master password. To let a '
     'colleague open a file, send the file and, separately, its key. Back up your keys from Settings: without your '
     'password or a backup, protected files cannot be opened.'):
        ('Chaque fichier protégé et chaque texte masqué a une clé, rangée ici et verrouillée par votre mot de '
         "passe principal. Pour permettre à un collègue d'ouvrir un fichier, envoyez-lui le fichier et, "
         'séparément, sa clé. Sauvegardez vos clés depuis les Paramètres : sans votre mot de passe ni sauvegarde, '
         'les fichiers protégés ne peuvent pas être ouverts.'),
    ('Every protected file has its own key, listed here by file name. Keys stay on this computer, locked by your '
     'master password.'):
        ('Chaque fichier protégé a sa propre clé, listée ici par nom de fichier. Les clés restent sur cet '
         'ordinateur, verrouillées par votre mot de passe principal.'),
    'Example':
        'Exemple',
    'Excel workbook (*.xlsx);;CSV file (*.csv)':
        'Classeur Excel (*.xlsx);;Fichier CSV (*.csv)',
    'Exit':
        'Quitter',
    'Export Key':
        'Exporter la clé',
    'Export Key…':
        'Exporter la clé…',
    'Exported. Anyone with {name} can open {label}. Keep it safe.':
        'Exportée. Toute personne qui a {name} peut ouvrir {label}. Gardez-la en lieu sûr.',
    'Failed: {message}':
        'Échec : {message}',
    'File':
        'Fichier',
    'File Not Supported':
        'Fichier non pris en charge',
    'File Too Large':
        'Fichier trop volumineux',
    'File keys and PDF passwords after':
        'Clés de fichiers et mots de passe PDF après',
    'File Explorer':   # shown after "Afficher dans"
        "l'Explorateur de fichiers",
    'File Manager':
        'le gestionnaire de fichiers',
    'Files':
        'Fichiers',
    'Files are copied, never changed. Encrypted files end in .encryptra.':
        'Les fichiers sont copiés, jamais modifiés. Les fichiers chiffrés se terminent par .encryptra.',
    'Finder':
        'Finder',
    'Finish':
        'Terminer',
    'Finnish personal ID':
        'Identifiant personnel finlandais',
    'Folders are not supported. Drop the files inside instead: {names}':
        "Les dossiers ne sont pas pris en charge. Déposez plutôt les fichiers qu'ils contiennent : {names}",
    'Found by':
        'Trouvé par',
    'French social security number':
        'Numéro de sécurité sociale français',
    'From your records':
        "D'après vos dossiers",
    'GPS coordinates':
        'Coordonnées GPS',
    'Health':
        'Santé',
    'Hidden details':
        'Informations masquées',
    'Hidden-details records after':
        "Relevés d'informations masquées après",
    'Hide Copied Text':
        'Masquer le texte copié',
    'Hide Details':
        'Masquer les informations',
    'Hide Selected Text':
        'Masquer le texte sélectionné',
    'Hide Selected Text…':
        'Masquer le texte sélectionné…',
    'Hide copied text':
        'Masquer le texte copié',
    'Hide details':
        'Masquer les informations',
    'Hide details before using AI':
        "Masquez les informations avant d'utiliser l'IA",
    'Hide password':
        'Masquer le mot de passe',
    'Hide the selected words':
        'Masquer les mots sélectionnés',
    'Hide the whole value':
        'Masquer toute la valeur',
    'Hide…':
        'Masquer…',
    'Hiding':
        'Masquage',
    'IBAN':
        'IBAN',
    'ID number':
        "Numéro d'identité",
    'ID numbers':
        "Numéros d'identité",
    'IP address':
        'Adresse IP',
    'Identifying description':
        'Description identifiante',
    'Immigration status':
        'Statut migratoire',
    'Import Key':
        'Importer une clé',
    'Import Key…':
        'Importer une clé…',
    'Import a key you were given?':
        "Importer une clé que l'on vous a donnée ?",
    'Imported key':
        'Clé importée',
    'In this folder:':
        'Dans ce dossier :',
    'Include Command or Control.':
        'Incluez Commande ou Contrôle.',
    'Irish Eircode':
        'Eircode irlandais',
    'Irish PPS number':
        'Numéro PPS irlandais',
    'Italian tax code':
        'Code fiscal italien',
    'JPEG, PNG, HEIC and other common photo types. The original is never changed.':
        "JPEG, PNG, HEIC et autres formats photo courants. L'original n'est jamais modifié.",
    'Keep as it is':
        'Laisser tel quel',
    'Key Needed':
        'Clé nécessaire',
    'Key backup (*.backup)':
        'Sauvegarde de clés (*.backup)',
    'Key backup (*.backup);;All files (*)':
        'Sauvegarde de clés (*.backup);;Tous les fichiers (*)',
    'Key for {label} imported.':
        'Clé de {label} importée.',
    'Key:':
        'Clé :',
    'Keys':
        'Clés',
    'Keys Restored':
        'Clés restaurées',
    'Keys past their delete date were destroyed: {names}.':
        'Les clés dont la date de suppression est passée ont été détruites : {names}.',
    'Labelled ID':
        'Identifiant étiqueté',
    'Language':
        'Langue',
    'Links, handles and IP addresses':
        'Liens, pseudonymes et adresses IP',
    'Lock Now':
        'Verrouiller maintenant',
    'Lock after no activity for':
        'Verrouiller après une inactivité de',
    'Lock with a password (opens in any PDF reader)':
        "Verrouiller par mot de passe (s'ouvre dans tout lecteur PDF)",
    'Locked PDF':
        'PDF verrouillé',
    'Locked with a password':
        'Verrouillé par mot de passe',
    'Locking clears any open text from the screen.':
        "Le verrouillage efface de l'écran tout texte ouvert.",
    'Look for details in the text':
        'Chercher des informations dans le texte',
    'Master password':
        'Mot de passe principal',
    'Master password used for that backup:':
        'Mot de passe principal utilisé pour cette sauvegarde :',
    'NIN or BVN':
        'NIN ou BVN',
    'Name':
        'Nom',
    'Name This Key':
        'Nommer cette clé',
    'Name after a title':
        'Nom après un titre',
    'National Insurance number':
        'Numéro National Insurance',
    'Never':
        'Jamais',
    'New password (at least 10 characters):':
        'Nouveau mot de passe (au moins 10 caractères) :',
    'Next':
        'Suivant',
    'Next to the original file':
        "À côté du fichier d'origine",
    'No codes from this text were found in the copied reply. Choose the text it came from.':
        "Aucun code de ce texte n'a été trouvé dans la réponse copiée. Choisissez le texte d'origine.",
    'No codes from this text were found in the reply. Check that the right text is chosen above.':
        "Aucun code de ce texte n'a été trouvé dans la réponse. Vérifiez que le bon texte est choisi ci-dessus.",
    'No key for {name} is saved on this computer.\nPaste the key you were given. It starts with ENCRYPTRA1.':
        ("Aucune clé pour {name} n'est enregistrée sur cet ordinateur.\nCollez la clé que l'on vous a donnée. Elle "
         'commence par ENCRYPTRA1.'),
    'No keys yet. Protect a file and its key will appear here.':
        "Aucune clé pour l'instant. Protégez un fichier et sa clé apparaîtra ici.",
    'No personal details were found.':
        "Aucune donnée personnelle n'a été trouvée.",
    'None of the saved passwords open this PDF.':
        "Aucun des mots de passe enregistrés n'ouvre ce PDF.",
    'Nordic personal ID number':
        "Numéro d'identité nordique",
    'Not Now':
        'Pas maintenant',
    'Not a Valid Key':
        'Clé non valide',
    'Not a file encrypted by Encryptra.':
        "Ce n'est pas un fichier chiffré par Encryptra.",
    'Not saved':
        'Non enregistré',
    'Nothing has been copied. Select the text, copy it, then press the shortcut again.':
        "Rien n'a été copié. Sélectionnez le texte, copiez-le, puis appuyez à nouveau sur le raccourci.",
    'Nothing has been hidden yet, so there is nothing to restore.':
        "Rien n'a encore été masqué, il n'y a donc rien à restaurer.",
    'Nothing hidden yet. Use Hide Details first.':
        "Rien de masqué pour l'instant. Utilisez d'abord Masquer les informations.",
    ("Once a hidden-details record is destroyed, the AI's replies can no longer be filled in, so the people in "
     'them stay hidden for good. Once a file key is destroyed, that file can never be opened again. Applies to new '
     'keys; set a date for older ones in Keys. Backups made before the date still hold the keys.'):
        ("Une fois un relevé d'informations masquées détruit, les réponses de l'IA ne peuvent plus être complétées "
         ": les personnes concernées restent masquées pour de bon. Une fois la clé d'un fichier détruite, ce "
         "fichier ne pourra plus jamais être ouvert. S'applique aux nouvelles clés ; fixez une date pour les plus "
         'anciennes dans Clés. Les sauvegardes faites avant cette date contiennent toujours les clés.'),
    "One per line. For example your own organisation's name.":
        'Un par ligne. Par exemple le nom de votre organisation.',
    'One per line. For example your partner organisations, local place names or project code names.':
        ('Un par ligne. Par exemple vos organisations partenaires, des noms de lieux locaux ou des noms de code de '
         'projets.'),
    'Online identifier':
        'Identifiant en ligne',
    'Only one of a kind':
        'Seul(e) de son genre',
    'Open Encryptra to set it up first.':
        "Ouvrez d'abord Encryptra pour le configurer.",
    'Open File':
        'Ouvrir un fichier',
    'Open File…':
        'Ouvrir un fichier…',
    ('Open a photo to remove the hidden details phones record, such as where it was taken. Drag across faces, name '
     'tags or signs to blur them, then save a safe copy.'):
        ('Ouvrez une photo pour retirer les informations cachées que les téléphones enregistrent, comme le lieu de '
         'la prise de vue. Faites glisser la souris sur les visages, badges ou panneaux pour les flouter, puis '
         'enregistrez une copie sécurisée.'),
    "Open the AI's Reply":
        "Ouvrir la réponse de l'IA",
    'Open {app}':
        'Ouvrir {app}',
    'Opened':
        'Ouvert',
    'Opened {name}. Choose the text it came from, then Restore Details.':
        "{name} ouvert. Choisissez le texte d'origine, puis Restaurer les informations.",
    'Original':
        'Original',
    'Other':
        'Autre',
    'PDF file (*.pdf);;Word document (*.docx);;Text file (*.txt)':
        'Fichier PDF (*.pdf);;Document Word (*.docx);;Fichier texte (*.txt)',
    'PDF files:':
        'Fichiers PDF :',
    'Passport machine-readable line':
        'Ligne lisible par machine du passeport',
    'Passport number':
        'Numéro de passeport',
    'Password Changed':
        'Mot de passe changé',
    'Password Needed':
        'Mot de passe nécessaire',
    'Password Not Changed':
        'Mot de passe inchangé',
    'Paste':
        'Coller',
    'Paste Key':
        'Coller la clé',
    'Paste Key…':
        'Coller une clé…',
    ('Paste a case note or open a Word, Excel, CSV or text file. Names, phone numbers, places and ID numbers are '
     'highlighted and replaced with codes such as [PERSON_1].<br><br>Untick anything that is safe to share, then '
     'choose <i>Copy Safe Version</i> and paste it into your AI tool.'):
        ('Collez une note de suivi ou ouvrez un fichier Word, Excel, CSV ou texte. Les noms, numéros de téléphone, '
         "lieux et numéros d'identité sont surlignés et remplacés par des codes comme [PERSON_1].<br><br>Décochez "
         'ce qui peut être partagé, puis choisissez <i>Copier la version sécurisée</i> et collez-la dans votre '
         "outil d'IA."),
    ('Paste a case note or open a file. Check what was found, then copy the safe version, or save it as a file to '
     'upload to your AI tool.'):
        ('Collez une note de suivi ou ouvrez un fichier. Vérifiez ce qui a été trouvé, puis copiez la version '
         "sécurisée, ou enregistrez-la comme fichier à envoyer à votre outil d'IA."),
    'Paste text here, or drop a .txt, .docx, .pdf, .csv or .xlsx file.':
        'Collez du texte ici, ou déposez un fichier .txt, .docx, .pdf, .csv ou .xlsx.',
    "Paste the AI's reply here, or open or drop a Word, PDF, Excel, CSV or text file.":
        "Collez ici la réponse de l'IA, ou ouvrez ou déposez un fichier Word, PDF, Excel, CSV ou texte.",
    "Paste the AI's reply here. The codes are replaced with the real names and numbers, on this computer only.":
        ("Collez ici la réponse de l'IA. Les codes sont remplacés par les vrais noms et numéros, sur cet "
         'ordinateur uniquement.'),
    ("Paste the AI's reply, or open the file it gave you. The real names and details are filled back in on this "
     'computer only.'):
        ("Collez la réponse de l'IA, ou ouvrez le fichier qu'elle vous a donné. Les vrais noms et informations "
         'sont remis en place sur cet ordinateur uniquement.'),
    'Pasted text':
        'Texte collé',
    'Payment card':
        'Carte de paiement',
    'Payment cards':
        'Cartes de paiement',
    'Person':
        'Personne',
    'Phone':
        'Téléphone',
    'Phone IMEI':
        'IMEI de téléphone',
    'Phone number':
        'Numéro de téléphone',
    'Phone numbers':
        'Numéros de téléphone',
    'Photo. Drag across an area to blur it.':
        'Photo. Faites glisser la souris sur une zone pour la flouter.',
    'Photos ({types});;All files (*)':
        'Photos ({types});;Tous les fichiers (*)',
    ('Photos from phones often record where they were taken. Remove that, and blur faces, name tags or signs, '
     'before a photo goes into a report or an AI tool.'):
        ('Les photos prises au téléphone enregistrent souvent le lieu de la prise de vue. Retirez-le, et floutez '
         "visages, badges ou panneaux, avant qu'une photo n'aille dans un rapport ou un outil d'IA."),
    'Place or address':
        'Lieu ou adresse',
    'Plus code':
        'Plus code',
    'Political opinion':
        'Opinion politique',
    'Possible name':
        'Nom possible',
    'Postcode':
        'Code postal',
    'Press one key combination.':
        'Appuyez sur une seule combinaison de touches.',
    'Protect Files':
        'Protéger des fichiers',
    'Protect files':
        'Protéger des fichiers',
    'Protect the people you serve.':
        'Protégez les personnes que vous accompagnez.',
    'Protected topic':
        'Sujet protégé',
    'Protected topics':
        'Sujets protégés',
    'Put the real details back':
        'Remettre les vraies informations',
    'Quick hide: {words}':
        'Masquage rapide : {words}',
    'Quit':
        'Quitter',
    'Quit {app}?':
        'Quitter {app} ?',
    'Refugee or case number':
        'Numéro de réfugié ou de dossier',
    'Related to someone known':
        'Lien avec une personne connue',
    'Religion or belief':
        'Religion ou croyance',
    'Repeat master password':
        'Répétez le mot de passe principal',
    'Repeat password':
        'Répétez le mot de passe',
    'Repeat the new password:':
        'Répétez le nouveau mot de passe :',
    'Replace Your Keys?':
        'Remplacer vos clés ?',
    'Replies that use these codes can no longer be restored, so the people in them stay hidden for good.':
        ('Les réponses qui utilisent ces codes ne pourront plus être restaurées : les personnes concernées restent '
         'masquées pour de bon.'),
    'Replies that use these codes can no longer be restored.':
        'Les réponses qui utilisent ces codes ne pourront plus être restaurées.',
    'Restore Copied Text':
        'Restaurer le texte copié',
    'Restore Details':
        'Restaurer les informations',
    'Restore Failed':
        'Échec de la restauration',
    'Restore copied text':
        'Restaurer le texte copié',
    'Restore details':
        'Restaurer les informations',
    'Restore from Backup':
        'Restaurer depuis une sauvegarde',
    'Restore from Backup…':
        'Restaurer depuis une sauvegarde…',
    'Restored reply':
        'Réponse restaurée',
    ('Restoring replaces the keys on this computer with the keys in the backup. Keys made since the backup will be '
     'lost unless they are also in it.'):
        ('La restauration remplace les clés de cet ordinateur par celles de la sauvegarde. Les clés créées depuis '
         "la sauvegarde seront perdues si elles n'y figurent pas aussi."),
    'Result':
        'Résultat',
    'Role in the community':
        'Rôle dans la communauté',
    'Romanian personal code':
        'Code personnel roumain',
    'START AGAIN':
        'RECOMMENCER',
    'Safe Photos':
        'Photos sécurisées',
    'Safe copy {date}':
        'Copie sécurisée {date}',
    'Safe photos':
        'Photos sécurisées',
    'Safe version':
        'Version sécurisée',
    'Safe version copied. Paste it into your AI tool.':
        "Version sécurisée copiée. Collez-la dans votre outil d'IA.",
    'Safe version copied. Paste it into your AI tool.{tip}':
        "Version sécurisée copiée. Collez-la dans votre outil d'IA.{tip}",
    'Save Safe Copy':
        'Enregistrer une copie sécurisée',
    'Save as Word File…':
        'Enregistrer en fichier Word…',
    'Save as {name} File':
        'Enregistrer en fichier {name}',
    'Save as {value} File…':
        'Enregistrer en fichier {value}…',
    'Saved as':
        'Enregistré sous',
    'Saved {name}':
        '{name} enregistré',
    'Saved {name}. Upload it to your AI tool.{tip}':
        "{name} enregistré. Envoyez-le à votre outil d'IA.{tip}",
    'Saved {name}: hidden details removed{blurred}.':
        '{name} enregistré : informations cachées retirées{blurred}.',
    'Save…':
        'Enregistrer…',
    'Se&ttings…':
        '&Paramètres…',
    'Search by file name':
        'Rechercher par nom de fichier',
    'Search keys':
        'Rechercher des clés',
    'Sections':
        'Sections',
    'Security':
        'Sécurité',
    'Select &All':
        '&Tout sélectionner',
    'Select Text First':
        "Sélectionnez d'abord du texte",
    'Select the words in the original text that should be hidden, then try again.':
        "Sélectionnez dans le texte d'origine les mots à masquer, puis réessayez.",
    'Select words in the original text that were missed, then choose what they are.':
        "Sélectionnez dans le texte d'origine les mots oubliés, puis choisissez ce qu'ils sont.",
    'Set Delete Date':
        'Fixer la date de suppression',
    'Set Delete Date…':
        'Fixer la date de suppression…',
    'Settings':
        'Paramètres',
    'Sexual life or orientation':
        'Vie ou orientation sexuelle',
    'Share photos safely':
        'Partagez vos photos en toute sécurité',
    'Shortcut Not Available':
        'Raccourci indisponible',
    'Shortcuts':
        'Raccourcis',
    'Shortcuts for Other Apps':
        'Raccourcis pour les autres applications',
    'Shortcuts in other apps':
        'Raccourcis dans les autres applications',
    'Shortcuts in other apps work on Windows and macOS only.':
        'Les raccourcis dans les autres applications ne fonctionnent que sous Windows et macOS.',
    'Show in {FILE_MANAGER}':
        'Afficher dans {FILE_MANAGER}',
    'Show password':
        'Afficher le mot de passe',
    'Skip Tour':
        'Passer la visite',
    'Skipped: no key.':
        'Ignoré : pas de clé.',
    'Skipped: no password.':
        'Ignoré : pas de mot de passe.',
    'Social Security number':
        'Numéro de sécurité sociale (États-Unis)',
    'Social media handle':
        'Pseudonyme de réseau social',
    'Something Went Wrong':
        'Un problème est survenu',
    'Spanish DNI or NIE':
        'DNI ou NIE espagnol',
    'Start Again':
        'Recommencer',
    'Step {number} of {total}':
        'Étape {number} sur {total}',
    'Still running in the {where} so your shortcuts keep working. Choose Quit there to close it fully.':
        ('Toujours actif dans la {where} pour que vos raccourcis continuent de fonctionner. Choisissez Quitter à '
         'cet endroit pour le fermer complètement.'),
    'Street address':
        'Adresse postale',
    'Suggest possible names (Mr, Mrs, Mallam, Alhaji, Hajiya and similar)':
        'Suggérer des noms possibles (M., Mme, Mallam, Alhaji, Hajiya et similaires)',
    ('Suggestions are filled in from the column names and contents. Check them before continuing. Every value in a '
     'hidden column is also hidden wherever it appears in notes and messages.'):
        ("Les suggestions sont faites d'après le nom et le contenu des colonnes. Vérifiez-les avant de continuer. "
         "Chaque valeur d'une colonne masquée est aussi masquée partout où elle apparaît dans les notes et les "
         'messages.'),
    'Supported files (*.txt *.md *.csv *.xlsx *.docx *.pdf);;All files (*)':
        'Fichiers pris en charge (*.txt *.md *.csv *.xlsx *.docx *.pdf);;Tous les fichiers (*)',
    'Take the &Tour':
        'Faire la &visite',
    'Tax ID':
        'Numéro fiscal',
    'Text':
        'texte',
    'Text file (*.txt);;Word document (*.docx)':
        'Fichier texte (*.txt);;Document Word (*.docx)',
    'Text it came from':
        "Texte d'origine",
    'Text it came from:':
        "Texte d'origine :",
    'That key belongs to a different file.':
        'Cette clé appartient à un autre fichier.',
    'That password does not open this vault.':
        "Ce mot de passe n'ouvre pas ce coffre de clés.",
    'The app is locked. Enter your master password to continue.':
        "L'application est verrouillée. Saisissez votre mot de passe principal pour continuer.",
    'The app will lock when the current files are finished.':
        "L'application se verrouillera une fois les fichiers en cours terminés.",
    'The copied text is larger than {MAX_OPEN_MB} MB. Open it in the app instead.':
        "Le texte copié dépasse {MAX_OPEN_MB} Mo. Ouvrez-le plutôt dans l'application.",
    'The file is damaged.':
        'Le fichier est endommagé.',
    'The file is incomplete. It may have been cut short while copying.':
        'Le fichier est incomplet. Il a peut-être été tronqué pendant la copie.',
    'The key does not match, or the file was changed after it was encrypted.':
        'La clé ne correspond pas, ou le fichier a été modifié après avoir été chiffré.',
    'The key for {label} will be destroyed on {date}.':
        'La clé de {label} sera détruite le {date}.',
    'The key for {label} will be kept until you delete it.':
        "La clé de {label} sera gardée jusqu'à ce que vous la supprimiez.",
    'The key vault could not be read: {exc}':
        "Le coffre de clés n'a pas pu être lu : {exc}",
    'The key vault is damaged: its password settings are not valid.':
        'Le coffre de clés est endommagé : ses paramètres de mot de passe ne sont pas valides.',
    'The key vault is damaged: {exc}':
        'Le coffre de clés est endommagé : {exc}',
    ('The last action did not finish.\n\n{exc}\n\nYour saved keys are not affected. If this keeps happening, '
     'restart the app.'):
        ("La dernière action n'a pas abouti.\n\n{exc}\n\nVos clés enregistrées ne sont pas touchées. Si cela se "
         "reproduit, redémarrez l'application."),
    'The reply with real details will appear here.':
        'La réponse avec les vraies informations apparaîtra ici.',
    'The text in Hide Details will be cleared. Copied or saved safe versions can still be restored later.':
        ('Le texte de Masquer les informations sera effacé. Les versions sécurisées copiées ou enregistrées '
         'pourront toujours être restaurées plus tard.'),
    'The two new passwords are different.':
        'Les deux nouveaux mots de passe sont différents.',
    'The two passwords are different.':
        'Les deux mots de passe sont différents.',
    'The vault is locked.':
        'Le coffre de clés est verrouillé.',
    'This PDF already has a password.':
        'Ce PDF a déjà un mot de passe.',
    'This PDF could not be read: {exc}':
        "Ce PDF n'a pas pu être lu : {exc}",
    'This PDF does not have a password.':
        "Ce PDF n'a pas de mot de passe.",
    ('This deletes your keys for good. Every file you protected and every text you hid can never be opened or '
     'restored again, even if you remember the password later.\n\nType {phrase} to delete everything and create a '
     'new password.'):
        ('Cela supprime vos clés pour de bon. Aucun fichier protégé ni aucun texte masqué ne pourra plus jamais '
         'être ouvert ou restauré, même si vous retrouvez le mot de passe plus tard.\n\nTapez {phrase} pour tout '
         'supprimer et créer un nouveau mot de passe.'),
    'This is not a file encrypted by Encryptra.':
        "Ce n'est pas un fichier chiffré par Encryptra.",
    'This is not an Encryptra key vault.':
        "Ce n'est pas un coffre de clés Encryptra.",
    'This is not an Encryptra key. It should start with ENCRYPTRA1.':
        "Ce n'est pas une clé Encryptra. Elle doit commencer par ENCRYPTRA1.",
    'This is the text you copied. Click Hide Details to replace personal details with codes.':
        ('Voici le texte que vous avez copié. Cliquez sur Masquer les informations pour remplacer les données '
         'personnelles par des codes.'),
    'This key is already saved.':
        'Cette clé est déjà enregistrée.',
    'This key is incomplete. Copy the whole line and try again.':
        'Cette clé est incomplète. Copiez toute la ligne et réessayez.',
    'This photo records the place where it was taken. The safe copy will not.':
        "Cette photo enregistre le lieu de la prise de vue. La copie sécurisée ne l'enregistrera pas.",
    'This vault was made by a newer version of the app. Please update.':
        "Ce coffre de clés a été créé par une version plus récente de l'application. Veuillez la mettre à jour.",
    'Ticked items are hidden. Untick anything that is safe to share.':
        'Les éléments cochés sont masqués. Décochez ce qui peut être partagé sans risque.',
    ('To hide or restore copied text from any app, add two keyboard shortcuts in your system settings.\n\nGNOME '
     '(Ubuntu, Fedora): Settings › Keyboard › View and Customise Shortcuts › Custom Shortcuts.\nKDE: System '
     'Settings › Keyboard › Shortcuts › Add New › Command or Script.\n\nUse these commands, with keys of your '
     'choice such as Ctrl+Alt+H and Ctrl+Alt+R:'):
        ("Pour masquer ou restaurer du texte copié depuis n'importe quelle application, ajoutez deux raccourcis "
         'clavier dans les paramètres du système.\n\nGNOME (Ubuntu, Fedora) : Paramètres › Clavier › Afficher et '
         'personnaliser les raccourcis › Raccourcis personnalisés.\nKDE : Configuration du système › Clavier › '
         'Raccourcis › Ajouter › Commande ou script.\n\nUtilisez ces commandes, avec les touches de votre choix '
         'comme Ctrl+Alt+H et Ctrl+Alt+R :'),
    'Trade union':
        'Syndicat',
    'Turn On Shortcuts':
        'Activer les raccourcis',
    'Type':
        'Type',
    'Type of detail':
        "Type d'information",
    'UK postcode':
        'Code postal britannique',
    'US ZIP code':
        'Code ZIP américain',
    'Undo Blur':
        'Annuler le flou',
    'Unlock':
        'Déverrouiller',
    'Unlocked':
        'Déverrouillé',
    'Use a letter, a number or F1 to F12 as the last key.':
        'Utilisez une lettre, un chiffre ou F1 à F12 comme dernière touche.',
    'Use at least {MIN_PASSWORD} characters.':
        'Utilisez au moins {MIN_PASSWORD} caractères.',
    'Use at least {count} characters. A short sentence is easy to remember and hard to guess.':
        'Utilisez au moins {count} caractères. Une courte phrase est facile à retenir et difficile à deviner.',
    'Vehicle plate':
        "Plaque d'immatriculation",
    'Vehicle plates':
        "Plaques d'immatriculation",
    'Violence and abuse':
        'Violences et abus',
    'Voter number':
        "Numéro d'électeur",
    'Web link':
        'Lien web',
    'Welcome to {app}':
        'Bienvenue dans {app}',
    'What to do':
        'Que faire',
    'Which file is this key for?':
        'À quel fichier correspond cette clé ?',
    'Windows did not accept {name} (error {err}).':
        "Windows n'a pas accepté {name} (erreur {err}).",
    'Windows keeps the Windows key for itself. Use Ctrl, Shift or Alt.':
        'Windows se réserve la touche Windows. Utilisez Ctrl, Maj ou Alt.',
    'Word document (*.docx);;Text file (*.txt)':
        'Document Word (*.docx);;Fichier texte (*.txt)',
    'Working…':
        'En cours…',
    'You can change or turn these off later in Settings.':
        'Vous pourrez les changer ou les désactiver plus tard dans les Paramètres.',
    'You will no longer have the password for {label}.':
        "Vous n'aurez plus le mot de passe de {label}.",
    'Your keys':
        'Vos clés',
    'Your keys were backed up to {name}.':
        'Vos clés ont été sauvegardées dans {name}.',
    'Your keys were restored. From now on, use the master password of the backup.':
        'Vos clés ont été restaurées. Utilisez désormais le mot de passe principal de la sauvegarde.',
    'Your master password was changed. Older backups still use the old password.':
        "Votre mot de passe principal a été changé. Les anciennes sauvegardes utilisent toujours l'ancien.",
    'menu bar':
        'barre des menus',
    'notification area':
        'zone de notification',
    '{APP_NAME} Tour':
        "Visite d'{APP_NAME}",
    '{app} &Guide':
        "&Guide d'{app}",
    '{app} Guide':
        "Guide d'{app}",
    '{label} can never be opened again.':
        '{label} ne pourra plus jamais être ouvert.',
    '{label} cannot be opened without this key unless you exported a copy.':
        '{label} ne peut pas être ouvert sans cette clé, sauf si vous en avez exporté une copie.',
    ('{name} cannot be opened here. Use a .txt, .docx, .pdf, .csv or .xlsx file. To encrypt or lock other files, '
     'use Protect Files.'):
        ('{name} ne peut pas être ouvert ici. Utilisez un fichier .txt, .docx, .pdf, .csv ou .xlsx. Pour chiffrer '
         "ou verrouiller d'autres fichiers, utilisez Protéger des fichiers."),
    '{name} could not be opened as a photo: {error}':
        "{name} n'a pas pu être ouvert comme photo : {error}",
    '{name} could not be read: {exc}':
        "{name} n'a pas pu être lu : {exc}",
    '{name} could not be saved.':
        "{name} n'a pas pu être enregistré.",
    '{name} could not be saved: {exc}':
        "{name} n'a pas pu être enregistré : {exc}",
    ('{name} has no text this app can read. It may be a scan or a photo of a page. Hide details in it with Safe '
     'Photos, or type the text out.'):
        ("{name} ne contient aucun texte lisible par l'application. Il s'agit peut-être d'un scan ou d'une photo "
         'de page. Masquez-en les informations avec Photos sécurisées, ou retapez le texte.'),
    ('{name} has {count} sheets with details in them.\nChoose one to open. The others are left out of the result,\n'
     'so open the file again for each one you need.'):
        ('{name} contient {count} feuilles avec des informations.\nChoisissez-en une à ouvrir. Les autres ne '
         'figurent pas dans le résultat,\nalors rouvrez le fichier pour chacune dont vous avez besoin.'),
    '{name} is empty.':
        '{name} est vide.',
    '{name} is larger than {MAX_OPEN_MB} MB.':
        '{name} dépasse {MAX_OPEN_MB} Mo.',
    ('{name} is larger than {MAX_OPEN_MB} MB. Split it into smaller files, or protect it as a whole in Protect '
     'Files.'):
        ('{name} dépasse {MAX_OPEN_MB} Mo. Découpez-le en fichiers plus petits, ou protégez-le en entier dans '
         'Protéger des fichiers.'),
    ('{name} is locked with a password. Open it in a PDF reader, save a copy without the password, then open that '
     'copy here.'):
        ('{name} est verrouillé par un mot de passe. Ouvrez-le dans un lecteur PDF, enregistrez une copie sans mot '
         'de passe, puis ouvrez cette copie ici.'),
    '{name} is not a supported photo type.':
        "{name} n'est pas un format photo pris en charge.",
    '{name}: this type of file is not supported here.':
        "{name} : ce type de fichier n'est pas pris en charge ici.",
    '{n} details':
        '{n} informations',
    '{n} details filled back in.':
        '{n} informations remises en place.',
    '{n} details hidden':
        '{n} détails masqués',
    '{n} details restored.':
        '{n} informations restaurées.',
    '{n} details will be hidden.':
        '{n} informations seront masquées.',
    '{n} details will be hidden{note}':
        '{n} informations seront masquées{note}',
    '{n} identifying descriptions':
        '{n} descriptions identifiantes',
    ('{n} of {total} rows are the only ones, or among very few, with their mix of {columns}. Someone who knows the '
     'community could still tell who they are. Hide one of these columns, or group the values (for example ages '
     '30–39) before sharing.'):
        ('{n} lignes sur {total} sont les seules, ou parmi les rares, à avoir leur combinaison de {columns}. '
         "Quelqu'un qui connaît la communauté pourrait encore savoir de qui il s'agit. Masquez l'une de ces "
         'colonnes, ou regroupez les valeurs (par exemple les âges 30–39) avant de partager.'),
    '{n} protected topics':
        '{n} sujets protégés',
    '{n} unticked items will stay visible: check them first.':
        "{n} éléments décochés resteront visibles : vérifiez-les d'abord.",
    ('{tagline}<br><br>This short tour shows what each part of the app does. Everything happens on this computer: '
     'nothing is uploaded and no account is needed.'):
        ("{tagline}<br><br>Cette courte visite montre à quoi sert chaque partie de l'application. Tout se passe "
         "sur cet ordinateur : rien n'est envoyé en ligne et aucun compte n'est nécessaire."),
}
