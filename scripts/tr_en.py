"""Надписи на экране — по-английски (озвучка остаётся русской).
tr(text): точный перевод из словаря; «до н. э.» → BC; без кириллицы — как есть."""
import re

EN = dict(x.split("|") for x in """1 ГОД|1 YEAR
1 ЛЕГИОН, ≈ 5 000|1 LEGION, ≈ 5,000 MEN
10 ДНЕЙ|10 DAYS
10 ЛЕГИОНОВ|10 LEGIONS
2 КОНСУЛА|2 CONSULS
20+ ИМПЕРАТОРОВ ЗА 50 ЛЕТ|20+ EMPERORS IN 50 YEARS
23 РАНЫ|23 STAB WOUNDS
25 000 СЕСТЕРЦИЕВ КАЖДОМУ СОЛДАТУ|25,000 SESTERCES TO EACH SOLDIER
365 ¼ ДНЯ|365 ¼ DAYS
37 СЛОНОВ|37 ELEPHANTS
7 ЦАРЕЙ|7 KINGS
800 КОРАБЛЕЙ|800 SHIPS
> 60 ЗАГОВОРЩИКОВ|> 60 CONSPIRATORS
> 80 000 ЧЕЛОВЕК|> 80,000 MEN
PRINCEPS — «ПЕРВЫЙ»|PRINCEPS — “FIRST CITIZEN”
«НЕТ»|“NO”
«СВОБОДА!»|“LIBERTY!”
ΡΩΜΑΙΟΙ — «РИМЛЯНЕ»|ΡΩΜΑΙΟΙ — “ROMANS”
АВРЕЛИАНОВА СТЕНА|AURELIAN WALLS
АГРИППА|AGRIPPA
АКВИТАНЫ|AQUITANI
АНТОНИЙ|ANTONY
АНТОНИНОВА ЧУМА|ANTONINE PLAGUE
АРВЕРНЫ|ARVERNI
АРИОВИСТ|ARIOVISTUS
АРМИНИЙ|ARMINIUS
АЭЦИЙ|AETIUS
Август|Augustus
Адрианополь|Adrianople
Акций|Actium
Аларих|Alaric
Алезия|Alesia
Александрия|Alexandria
Антиохия|Antioch
Аполлония|Apollonia
Аттила|Attila
Аускул|Asculum
Афины|Athens
БЕЛЬГИ|BELGAE
БУРГУНДЫ|BURGUNDIANS
Бибракта|Bibracte
Брундизий|Brundisium
ВАНДАЛЫ|VANDALS
ВЕНЕТЫ|VENETI
ВЕСПАСИАН|VESPASIAN
ВЕСТГОТЫ|VISIGOTHS
ВИТЕЛЛИЙ|VITELLIUS
ВОСТОЧНАЯ РИМСКАЯ ИМПЕРИЯ|EASTERN ROMAN EMPIRE
Верцингеторикс|Vercingetorix
Виндобона|Vindobona
Вифлеем|Bethlehem
ГАЛЕРИЙ|GALERIUS
ГАЛЛИЯ|GAUL
ГАЛЛЫ|GAULS
ГАЛЛЬСКАЯ ИМПЕРИЯ|GALLIC EMPIRE
ГАЛЬБА|GALBA
ГЕЛЬВЕТЫ|HELVETII
ГЕРМАНИЯ|GERMANIA
ГРЕКИ|GREEKS
ГУННЫ|HUNS
Гадес|Gades
Гай Юлий Цезарь|Julius Caesar
Ганнибал|Hannibal
Гезориак|Gesoriacum
Гераклея|Heraclea
Герговия|Gergovia
ДАКИЯ|DACIA
ДЕРЖАВА САСАНИДОВ|SASANIAN EMPIRE
ДЕРЖАВА СЕЛЕВКИДОВ|SELEUCID EMPIRE
ДИОКЛЕТИАН|DIOCLETIAN
ДОЛГИ: МИЛЛИОНЫ СЕСТЕРЦИЕВ|DEBTS: MILLIONS OF SESTERCES
Диоклетиан|Diocletian
Диррахий|Dyrrhachium
Дувр|Dover
ЕГИПЕТ|EGYPT
Женева|Geneva
ЗАПАДНАЯ РИМСКАЯ ИМПЕРИЯ|WESTERN ROMAN EMPIRE
Зама|Zama
Зела|Zela
Зенобия|Zenobia
ИСПАНСКИЙ|SPANISH
ИТАЛИЯ|ITALY
ИТАЛЬЯНСКИЙ|ITALIAN
ИЮЛЬ — JULIUS|JULY — JULIUS
Иерусалим|Jerusalem
Илерда|Ilerda
КАЛИГУЛА|CALIGULA
КАРФАГЕН|CARTHAGE
КЛАВДИЙ|CLAUDIUS
КОММОД|COMMODUS
КОНСТАНЦИЙ|CONSTANTIUS
КОРОЛЕВСТВО ОДОАКРА|KINGDOM OF ODOACER
Канны|Cannae
Капри|Capri
Капуя|Capua
Каррах|Carrhae
Карфаген|Carthage
Каталаунские поля|Catalaunian Fields
Клеопатра VII|Cleopatra VII
Константин Великий|Constantine the Great
Константинополь|Constantinople
Коринф|Corinth
Ктесифон|Ctesiphon
ЛАТИНЫ|LATINS
Лондиний|Londinium
МАКЕДОНИЯ|MACEDON
МАКСИМИАН|MAXIMIAN
МАРИЙ|MARIUS
Марк Аврелий|Marcus Aurelius
Марк Лициний Красс|Marcus Licinius Crassus
Массилия|Massilia
Медиолан|Mediolanum
Мизен|Misenum
Милет|Miletus
Мунда|Munda
Мутина|Mutina
НЕРВИИ|NERVII
НЕРОН|NERO
НУМИДИЯ|NUMIDIA
Навлох|Naulochus
Неаполь|Neapolis
Новый Карфаген|New Carthage
Нола|Nola
ОКТАВИАН|OCTAVIAN
ОТОН|OTHO
Октавиан|Octavian
ПАЛЬМИРА|PALMYRA
ПАРФИЯ|PARTHIA
ПЕРГАМ|PERGAMON
ПОМПЕЙ И СЕНАТ|POMPEY & THE SENATE
ПОРТУГАЛЬСКИЙ|PORTUGUESE
ПРОСКРИПЦИИ|PROSCRIPTIONS
Пальмира|Palmyra
Пергам|Pergamon
Пирр|Pyrrhus
Помпеи|Pompeii
Помпей Великий|Pompey the Great
РЕЙН|RHINE
РИМ|ROME
РИМСКАЯ ИМПЕРИЯ|ROMAN EMPIRE
РИМСКАЯ РЕСПУБЛИКА|ROMAN REPUBLIC
РУМЫНСКИЙ|ROMANIAN
Равенна|Ravenna
Рим|Rome
Родос|Rhodes
Рубикон|Rubicon
САМНИТЫ|SAMNITES
СЕКВАНЫ|SEQUANI
СЕНОНЫ|SENONES
СИЦИЛИЯ|SICILY
СУЛЛА|SULLA
Самбра|Sabis River
Сармизегетуза|Sarmizegetusa
Септимий Север|Septimius Severus
Сиракузы|Syracuse
Сципион Африканский|Scipio Africanus
ТИБЕРИЙ|TIBERIUS
ТРОН НА ПРОДАЖУ|THRONE FOR SALE
ТЫСЯЧИ РИМЛЯН ПОГИБЛИ|THOUSANDS OF ROMANS DEAD
Тапс|Thapsus
Тарент|Tarentum
Тарс|Tarsus
Тевтобургский лес|Teutoburg Forest
Тразименское озеро|Lake Trasimene
Траян|Trajan
Требия|Trebia
Трир|Treveri
ФРАНКИ|FRANKS
ФРАНЦУЗСКИЙ|FRENCH
Фармакуза|Pharmacusa
Фарсал|Pharsalus
Филиппы|Philippi
ЦИЗАЛЬПИЙСКАЯ ГАЛЛИЯ|CISALPINE GAUL
ЦИЦЕРОН УБИТ|CICERO KILLED
ЭДУИ|AEDUI
ЭПИР|EPIRUS
ЭТРУСКИ|ETRUSCANS
Эборак|Eboracum
Эдесса|Edessa
≈ 1 000 000 ПОГИБШИХ?|≈ 1,000,000 DEAD?
≈ 26 000 ЧЕЛОВЕК|≈ 26,000 MEN
≈ 5 000 000 КМ²|≈ 5,000,000 KM²""".splitlines())


def tr(text):
    if not text:
        return text
    if text in EN:
        return re.sub(r"(?<=\d) (?=\d{3}(?!\d))", ",", EN[text])
    text = re.sub(r"(\d+) н\. э\.", r"AD \1", text.replace("до н. э.", "BC"))
    if re.search("[А-Яа-яЁё]", text):
        raise SystemExit("нет перевода надписи: %r" % text)
    return re.sub(r"(?<=\d) (?=\d{3}(?!\d))", ",", text)
