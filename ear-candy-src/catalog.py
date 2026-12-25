"""What ships, and where. Recipes not listed here exist only as ingredients for others."""
CATALOG = {
 '01 Risers': 'Aurinkotuuli Nousu Tuisku Kiihdytys Hälytysnousu Suihkukone Jaalautta Raivo Kuplinta Hakkelus Kevattulva Revontulimyrsky Yojuna Ukkosrintama Hurmos Hurtta Pitka_Yo Terasmyrsky',
 '02 Downlifters': 'Putous Turbiini Syoksy Jarrutus Haihtuminen Helmisade Syvyys Lumivyory Vajoaminen Hautaus Laskeuma Metallisade Kaukana',
 '03 Impacts': 'Ukkonen Jaanmurtaja Avanto Karhu Luola Pato Sampo Ukko Kumu Kivi Kirves Pajavasara Teurastamo Rautaovi Vasara Kilpi Halkeama Salama Jaatikko',
 '04 Reverses': 'Taputus Nielu Takaisin Sini Railakka Hiisi Symbaali Kellonsoitto Kaamos Revontuli Hohde Tyven Pitka_Symbaali Teraspyorre Hyoky',
 '05 Transitions': 'Sivallus Viuhu Suihkaus Tuulahdus Puuska Merituuli Loyly Hoyry Vihta Kylma_Vesi Kettinki Rummutus Hyppy Oikosulku Nauha Levyjarru Kelaus Haamu Sirpale Rae Siirtyma Rumpusatula',
 '06 Ear Candy': 'Railo Jaapuikko Riite Pakkanen Halla Kohva Peilijaa Risu Tikka Kelo Tuohi Kovakuoriainen Kanto Hirvi Kiuas Pisara Hiillos Lauteet Suokaasu Rahka Sammakko Hyttynen Sudenkorento Lumme Heinasirkka Juolukka Magneetti Avaruus Kuura Kantele Vainamoinen Louhi Jouhikko Porokello Kellokukka Lasi Aino Sahalaitos Rele Muuntaja Raitiovaunu Hairio Pirstale Bittisade Ruoste Usva Kuikka Terva Marja Tahti Tulikarpanen Sahkokala Ahtojaa',
 '07 Loops': 'Pakkasyo Metsatyo Suotanssi Tikitys Henkikulkue Konehalli Rakka Generaattori Viive Katko Modulaari Morse Kaivos Revontulipulssi Juhannus Polyrytmi Lasihelmi Varjo',
 '08 Atmospheres': 'Lumisade Nuotio Tehdassali Pimea Vinyyli C_Kasetti Vakijoukko Sade Meri Suon_Yo Taivaankansi Luolasto Ratapiha Voimala',
 '09 Voices': 'Noita Loitsu Joiku Peikko Susi Menninkainen Keiju Hengahdys Sisaanhengitys Sisu Syvemmalle Hiljaa Tanssi Valo Yo_ Pohjoinen Yhteys_Katkesi Lahemmas Kansa Huuto',
 '10 Dub and Stabs': 'Tuonela Talvi Syksy Satama Yovuoro Savu Takaisku Kumina Halytys Lokki Kaiku Kierto Jousikaiku Rautalanka Rihma Sumutorvi'.replace('Takaisku ', ''),
}
CATALOG = {k: v.replace('ä', 'a').split() for k, v in CATALOG.items()}

# The same gesture performed at several lengths, in beats.
LENGTHS = {k: [float(q) if '.' in q else int(q) for q in v.split(',')] for k, v in (p.split(':') for p in """
Aurinkotuuli:1,4,8 Nousu:2,8,16 Tuisku:2,4,16 Kiihdytys:4,8,16 Halytysnousu:1,4,16 Suihkukone:1,2,16 Jaalautta:2,4,16
Raivo:2,8,16 Kuplinta:4,8,16 Hakkelus:2,8,16 Kevattulva:4,8,32 Revontulimyrsky:4,16,32 Yojuna:8,16,32 Ukkosrintama:4,8,32
Hurmos:2,8,32 Hurtta:4,8,32 Pitka_Yo:16,64 Terasmyrsky:16,64
Putous:2,8,16 Turbiini:1,4,8 Syoksy:1,2,8 Jarrutus:2,8 Haihtuminen:2,8 Helmisade:2,4,8 Syvyys:2,8 Lumivyory:4,16
Vajoaminen:4,16 Hautaus:4,16 Laskeuma:1,4,16 Metallisade:4,16 Kaukana:8,32
Taputus:1,2 Nielu:0.5,1 Takaisin:1,2,4 Sini:1,2,4 Railakka:1,2,4 Hiisi:1,2 Symbaali:1,2,4 Kellonsoitto:2,4,8 Kaamos:2,4,8
Revontuli:2,4,8 Hohde:2,4,8 Tyven:2,4 Pitka_Symbaali:8,16 Teraspyorre:4,8
""".split())}
# Free-length sounds that also come short and dry (tight) or in a huge space (long).
TIGHT = 'Ukkonen Jaanmurtaja Karhu Ukko Kumu Kivi Pato Rautaovi Vasara Kilpi Halkeama Tuonela Talvi Syksy Satama Yovuoro Loyly Hoyry'.split()
LONG = 'Jaanmurtaja Karhu Kumu Kirves Pajavasara Teurastamo Rautaovi Vasara Halkeama'.split()
LABEL = {.5: 'half beat', 1: '1 beat', 2: '2 beats', 4: '1 bar', 8: '2 bars', 16: '4 bars', 32: '8 bars', 64: '16 bars', 80: '20 bars'}
SPLIT = {'01 Risers': (4, 8), '02 Downlifters': (4, 8), '04 Reverses': (2, 4)}      # longest Short, longest Medium
