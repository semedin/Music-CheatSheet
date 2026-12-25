"""What ships, and where. Recipes not listed here exist only as ingredients for others."""
CATALOG = {
 '01 Risers': 'Aurinkotuuli Nousu Tuisku Kiihdytys Hälytysnousu Suihkukone Jaalautta Raivo Kuplinta Hakkelus Kevattulva Revontulimyrsky Yojuna Ukkosrintama Hurmos Hurtta Pitka_Yo Terasmyrsky',
 '02 Downlifters': 'Putous Turbiini Syoksy Jarrutus Haihtuminen Helmisade Syvyys Lumivyory Vajoaminen Hautaus Laskeuma Metallisade Kaukana',
 '03 Impacts': 'Ukkonen Jaanmurtaja Avanto Karhu Luola Pato Sampo Ukko Kumu Kivi Kirves Pajavasara Teurastamo Rautaovi Vasara Kilpi Halkeama Salama Jaatikko',
 '04 Reverses': 'Taputus Nielu Takaisin Sini Railakka Hiisi Symbaali Kellonsoitto Kaamos Revontuli Hohde Tyven Pitka_Symbaali Teraspyorre Hyoky',
 '05 Transitions': 'Viuhu Suihkaus Merituuli Loyly Hoyry Vihta Kylma_Vesi Kettinki Rummutus Hyppy Oikosulku Nauha Levyjarru Kelaus Haamu Sirpale Rae Siirtyma Rumpusatula',
 '06 Ear Candy': 'Railo Jaapuikko Riite Pakkanen Halla Kohva Peilijaa Risu Tikka Kelo Tuohi Kovakuoriainen Kanto Hirvi Kiuas Pisara Hiillos Lauteet Suokaasu Rahka Sammakko Hyttynen Sudenkorento Lumme Heinasirkka Juolukka Magneetti Avaruus Kuura Kantele Vainamoinen Louhi Jouhikko Porokello Kellokukka Lasi Aino Sahalaitos Rele Muuntaja Raitiovaunu Hairio Pirstale Bittisade Ruoste Usva Kuikka Terva Marja Tahti Tulikarpanen Sahkokala Ahtojaa',
 '07 Loops': 'Pakkasyo Metsatyo Suotanssi Tikitys Henkikulkue Konehalli Rakka Generaattori Viive Katko Modulaari Morse Kaivos Revontulipulssi Juhannus Polyrytmi Lasihelmi Varjo',
 '08 Atmospheres': 'Lumisade Nuotio Tehdassali Pimea Vinyyli C_Kasetti Vakijoukko Sade Meri Suon_Yo Taivaankansi Luolasto Ratapiha Voimala',
 '09 Voices': 'Noita Loitsu Joiku Peikko Susi Menninkainen Keiju Hengahdys Sisaanhengitys Sisu Syvemmalle Hiljaa Tanssi Valo Yo_ Pohjoinen Yhteys_Katkesi Lahemmas Kansa Huuto',
 '10 Dub and Stabs': 'Tuonela Talvi Syksy Satama Yovuoro Savu Takaisku Kumina Halytys Lokki Kaiku Kierto Jousikaiku Rautalanka Rihma Sumutorvi'.replace('Takaisku ', ''),
}
CATALOG = {k: v.replace('ä', 'a').split() for k, v in CATALOG.items()}
