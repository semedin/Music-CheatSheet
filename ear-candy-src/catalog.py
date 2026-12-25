"""What ships, and where. Recipes not listed here exist only as ingredients for others."""
CATALOG = {
 '01 Risers': 'Aurinkotuuli Nousu Tuisku Kiihdytys Hälytysnousu Suihkukone Jaalautta Raivo Kuplinta Hakkelus Kevattulva Revontulimyrsky Yojuna Ukkosrintama Hurmos Hurtta Pitka_Yo Terasmyrsky',
 '02 Downlifters': 'Putous Turbiini Syoksy Jarrutus Haihtuminen Helmisade Syvyys Lumivyory Vajoaminen Hautaus Laskeuma Metallisade Kaukana',
 '03 Impacts': 'Ukkonen Jaanmurtaja Avanto Karhu Luola Pato Sampo Ukko Kumu Kivi Kirves Pajavasara Teurastamo Rautaovi Vasara Kilpi Halkeama Salama Jaatikko',
 '04 Reverses': 'Taputus Nielu Takaisin Sini Railakka Hiisi Symbaali Kellonsoitto Kaamos Revontuli Hohde Tyven Pitka_Symbaali Teraspyorre Hyoky',
 '05 Transitions': 'Sivallus Viuhu Suihkaus Tuulahdus Puuska Merituuli Loyly Hoyry Vihta Kylma_Vesi Kettinki Rummutus Hyppy Oikosulku Nauha Levyjarru Kelaus Haamu Sirpale Rae Siirtyma Rumpusatula',
 '06 Ear Candy': 'Railo Jaapuikko Riite Pakkanen Halla Kohva Peilijaa Risu Tikka Kelo Tuohi Kovakuoriainen Kanto Hirvi Kiuas Pisara Hiillos Lauteet Suokaasu Rahka Sammakko Hyttynen Sudenkorento Lumme Heinasirkka Juolukka Magneetti Avaruus Kuura Kantele Vainamoinen Louhi Jouhikko Porokello Kellokukka Lasi Aino Sahalaitos Rele Muuntaja Raitiovaunu Hairio Pirstale Bittisade Ruoste Usva Kuikka Terva Marja Tahti Tulikarpanen Sahkokala Ahtojaa '
  'Sammon_Siru Kirjokansi Ilmarinen Karkaisu Raudan_Synty Kirstu Yhdeksan_Lukkoa Ilmatar_Henki Sotkan_Muna Kultamuna Tulen_Synty Ukon_Vasama Vellamo Ahti Aallotar Iku_Turso Tuonen_Virta Aino_Lohena Vaskivene Tapio Mielikki Nyyrikki Otso Hiiden_Hirvi Hiiden_Hevonen Kultakaki Iso_Tammi Pellervoinen Hauenleuka Viisikielinen Joukahainen Lemminkainen_Koottu Tuonelan_Joutsen Kullervon_Sarvi Louhen_Kynnet Loviatar Syojatar Kalma Manala Kyyn_Kieli Vipunen Kultaneito Kyllikin_Koru Kuutar Paivatar Vakoinen_Taika Taikarumpu',
 '07 Loops': 'Pakkasyo Metsatyo Suotanssi Tikitys Henkikulkue Konehalli Rakka Generaattori Viive Katko Modulaari Morse Kaivos Revontulipulssi Juhannus Polyrytmi Lasihelmi Varjo',
 '08 Atmospheres': 'Lumisade Nuotio Tehdassali Pimea Vinyyli C_Kasetti Vakijoukko Sade Meri Suon_Yo Taivaankansi Luolasto Ratapiha Voimala',
 '09 Voices': 'Noita Loitsu Joiku Peikko Susi Menninkainen Keiju Hengahdys Sisaanhengitys Sisu Syvemmalle Hiljaa Tanssi Valo Yo_ Pohjoinen Yhteys_Katkesi Lahemmas Kansa Huuto',
 '10 Dub and Stabs': 'Tuonela Talvi Syksy Satama Yovuoro Savu Takaisku Kumina Halytys Lokki Kaiku Kierto Jousikaiku Rautalanka Rihma Sumutorvi'.replace('Takaisku ', ''),
 '12 Joiku Riffs': 'Kaukomieli Vakavanha Lauloi Mieleni Pohjan_Neito Kyllikki Ilmatar Vellamo_Laulu Marjatta Ainon_Laulu Karjankutsu Lemminkainen Tapiola Kultarinta Karhunpeijaiset Sammon_Taonta Louhen_Kutsu Kullervo_Laulu',      # 11 is the JFK set, see chops.py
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
LABEL = {.5: 'half beat', 1: '1 beat', 2: '2 beats', 4: '1 bar', 8: '2 bars', 16: '4 bars', 32: '8 bars', 64: '16 bars', 80: '20 bars', 10: '10 beats'}
SPLIT = {'01 Risers': (4, 8), '02 Downlifters': (4, 8), '04 Reverses': (2, 4)}      # longest Short, longest Medium

# Ear candy at other sizes: factor applied to decays, gestures and event counts. Sounds that are short by nature have no short version.
_f = lambda t: {k: float(v) for k, v in (p.split(':') for p in t.split())}
SHORTER = _f("""
Railo:0.54 Pakkanen:0.60 Halla:0.60 Peilijaa:0.36 Tikka:0.60 Tuohi:0.60 Kiuas:0.48 Pisara:0.60 Hiillos:0.27
Lauteet:0.50 Suokaasu:0.43 Sammakko:0.60 Hyttynen:0.30 Sudenkorento:0.56 Heinasirkka:0.60 Juolukka:0.60 Magneetti:0.22 Avaruus:0.22
Kuura:0.21 Kantele:0.50 Vainamoinen:0.35 Louhi:0.36 Jouhikko:0.36 Kellokukka:0.29 Lasi:0.20 Aino:0.49 Muuntaja:0.55
Raitiovaunu:0.21 Hairio:0.60 Pirstale:0.59 Bittisade:0.42 Ruoste:0.60 Usva:0.20 Kuikka:0.24 Terva:0.60 Marja:0.60
Tahti:0.60 Ahtojaa:0.20 Sammon_Siru:0.55 Kirjokansi:0.20 Ilmarinen:0.60 Karkaisu:0.49 Raudan_Synty:0.57 Kirstu:0.52 Yhdeksan_Lukkoa:0.32
Ilmatar_Henki:0.22 Sotkan_Muna:0.23 Kultamuna:0.27 Tulen_Synty:0.60 Vellamo:0.30 Ahti:0.60 Aallotar:0.24 Iku_Turso:0.51 Tuonen_Virta:0.21
Aino_Lohena:0.60 Vaskivene:0.40 Tapio:0.60 Mielikki:0.39 Nyyrikki:0.40 Otso:0.44 Hiiden_Hirvi:0.31 Hiiden_Hevonen:0.60 Kultakaki:0.38
Iso_Tammi:0.34 Pellervoinen:0.44 Hauenleuka:0.60 Viisikielinen:0.40 Joukahainen:0.25 Lemminkainen_Koottu:0.23 Tuonelan_Joutsen:0.20 Kullervon_Sarvi:0.35 Louhen_Kynnet:0.60
Loviatar:0.34 Syojatar:0.60 Kalma:0.25 Manala:0.24 Kyyn_Kieli:0.60 Vipunen:0.45 Kultaneito:0.31 Kyllikin_Koru:0.60 Kuutar:0.20
Paivatar:0.36 Vakoinen_Taika:0.39
""")
LONGER = _f("""
Railo:4.0 Jaapuikko:4.0 Riite:4.0 Pakkanen:4.0 Halla:4.0 Kohva:4.0 Peilijaa:2.9 Risu:4.0 Tikka:4.0
Kelo:4.0 Tuohi:4.0 Kovakuoriainen:4.0 Kanto:4.0 Hirvi:4.0 Kiuas:3.9 Pisara:4.0 Hiillos:2.2 Lauteet:4.0
Suokaasu:3.5 Rahka:4.0 Sammakko:4.0 Hyttynen:2.5 Sudenkorento:4.0 Lumme:4.0 Heinasirkka:4.0 Juolukka:4.0 Magneetti:1.8
Avaruus:1.8 Kuura:1.8 Kantele:4.0 Vainamoinen:2.8 Louhi:2.9 Jouhikko:2.9 Porokello:4.0 Kellokukka:2.3 Lasi:1.8
Aino:4.0 Sahalaitos:4.0 Rele:4.0 Muuntaja:4.0 Raitiovaunu:1.8 Hairio:4.0 Pirstale:4.0 Bittisade:3.4 Ruoste:4.0
Usva:1.8 Kuikka:2.0 Terva:4.0 Marja:4.0 Tahti:4.0 Tulikarpanen:4.0 Sahkokala:4.0 Ahtojaa:1.8 Sammon_Siru:4.0
Kirjokansi:1.8 Ilmarinen:4.0 Karkaisu:4.0 Raudan_Synty:4.0 Kirstu:4.0 Yhdeksan_Lukkoa:2.6 Ilmatar_Henki:1.8 Sotkan_Muna:1.8 Kultamuna:2.2
Tulen_Synty:4.0 Ukon_Vasama:4.0 Vellamo:2.4 Ahti:4.0 Aallotar:1.9 Iku_Turso:4.0 Tuonen_Virta:1.8 Aino_Lohena:4.0 Vaskivene:3.3
Tapio:4.0 Mielikki:3.2 Nyyrikki:3.2 Otso:3.6 Hiiden_Hirvi:2.5 Hiiden_Hevonen:4.0 Kultakaki:3.1 Iso_Tammi:2.7 Pellervoinen:3.5
Hauenleuka:4.0 Viisikielinen:3.2 Joukahainen:2.0 Lemminkainen_Koottu:1.8 Tuonelan_Joutsen:1.8 Kullervon_Sarvi:2.9 Louhen_Kynnet:4.0 Loviatar:2.7 Syojatar:4.0
Kalma:2.1 Manala:2.0 Kyyn_Kieli:4.0 Vipunen:3.6 Kultaneito:2.6 Kyllikin_Koru:4.0 Kuutar:1.8 Paivatar:2.9 Vakoinen_Taika:3.2
Taikarumpu:4.0
""")

# Semitones from F, chosen to stay close to the original register. These sounds are rendered again in every key.
KEYS = dict(zip(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'), (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6)))
KEYED = ('01 Risers', '03 Impacts', '04 Reverses', '06 Ear Candy', '10 Dub and Stabs', '12 Joiku Riffs')
