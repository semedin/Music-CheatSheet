#!/bin/bash
# Raw lines for Helsinki x Berlin, one file per chunk so that each can be set on the grid.
# Needs: apt install festival festvox-suopuhe-lj festvox-suopuhe-mv libttspico-utils
cd "$(dirname "$0")/hxb"
finnish() { # voice name text
  [ "$1" = f ] && v=voice_suo_fi_lj_diphone || v=voice_hy_fi_mv_diphone
  printf '(%s)\n(utt.save.wave (utt.synth (Utterance Text "%s")) "f%s_%s.wav" "riff")\n' $v "$3" "$1" "$2" | iconv -f UTF-8 -t ISO-8859-1 > /tmp/h_$1_$2.scm
  festival -b /tmp/h_$1_$2.scm; rm /tmp/h_$1_$2.scm; }
pico() { pico2wave -l "$1" -w "$2.wav" "$3"; }
while IFS='|' read -r l n t; do [ -z "$l" ] && continue; case $l in ff) finnish f $n "$t";; fm) finnish m $n "$t";; de) pico de-DE de_$n "$t";; en) pico en-GB en_$n "$t";; esac; done <<'L'
de|nicht|nicht
de|aufhoeren|aufhören
de|tiefer|tiefer
de|lauter|lauter
de|licht|Licht
de|dunkel|dunkel
de|strom|Strom
de|tanz|tanz
de|nacht|Nacht
de|kalt|kalt
de|heiss|heiß
de|noch|noch
de|eine|eine
de|nie|nie
de|nachhause|nach Hause
de|hoerzu|hör zu
de|berlin|Berlin
de|helsinki|Helsinki
de|eins|eins
de|zwei|zwei
de|drei|drei
de|vier|vier
de|naechste|Nächste Station.
de|tanzflaeche|Tanzfläche.
de|einsteigen|Einsteigen, bitte.
de|tueren|Türen schließen.
de|maschine|Maschine
de|bewegdich|beweg dich
de|gleis|Der Zug nach Helsinki fährt heute von Gleis zwei. Bitte Vorsicht bei der Einfahrt.
de|morgen|Es ist sieben Uhr zwanzig. Guten Morgen, Berlin.
de|keinelichter|Keine Uhren. Keine Fenster. Nur Musik.
en|dont|don't
en|stop|stop
en|deeper|deeper
en|twocities|Two cities.
en|onenight|One night.
en|nextstop|Next stop
en|thefloor|the floor
en|allnight|all night
en|letitgo|let it go
en|move|move
en|hold|hold it
en|now|now
en|louder|louder
en|comeon|come on
en|feelthat|feel that
en|goodmorning|good morning
ff|ala|älä
ff|pysahdy|pysähdy
ff|syvemmalle|syvemmälle
ff|kovempaa|kovempaa
ff|valo|valo
ff|pimea|pimeä
ff|sahko|sähkö
ff|tanssi|tanssi
ff|yo|yö
ff|kylma|kylmä
ff|kuuma|kuuma
ff|viela|vielä
ff|yksi|yksi
ff|kaksi|kaksi
ff|kolme|kolme
ff|nelja|neljä
ff|eikotiin|ei kotiin
ff|kuuntele|kuuntele
ff|helsinki|helsinki
ff|berliini|berliini
ff|seuraava|seuraava asema
ff|tanssilattia|tanssilattia
ff|ovet|ovet sulkeutuvat
ff|kone|kone
ff|liiku|liiku
ff|aamu|hyvää huomenta helsinki. kello on seitsemän kaksikymmentä
ff|juna|juna berliiniin lähtee raiteelta kaksi. varokaa ovia
fm|syvemmalle|syvemmälle
fm|kovempaa|kovempaa
fm|kone|kone
fm|yo|yö
fm|eikelloja|ei kelloja, ei ikkunoita. vain musiikki
fm|helsinki|helsinki
fm|sahko|sähkö
fm|liiku|liiku
L
