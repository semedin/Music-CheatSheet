#!/bin/bash
# Renders the raw Finnish lines and their phoneme timings.
# Needs: apt install festival festvox-suopuhe-lj festvox-suopuhe-mv
cd "$(dirname "$0")"
say() { # name voice text
  printf '(%s)\n(set! u (utt.synth (Utterance Text "%s")))\n(utt.save.wave u "%s.wav" "riff")\n(utt.save.segs u "%s.lab")\n' "$2" "$3" "$1" "$1" | iconv -f UTF-8 -t ISO-8859-1 > "/tmp/say_$1.scm"
  festival -b "/tmp/say_$1.scm"; rm "/tmp/say_$1.scm"
}
F=voice_suo_fi_lj_diphone; M=voice_hy_fi_mv_diphone
say sisu $M "sisu" &            say yo $F "yö" &                 say syvemmalle $M "syvemmälle" &
say hiljaa $F "hiljaa" &        say tanssi $F "tanssi" &         say valo $F "valo" &
say radio $M "pohjoinen asema, kuuletteko. lumi peittää linjan. vaihto" &
say loppu $M "yhteys katkesi, odottakaa" &
say lahemmas $F "tule lähemmäs. yö on pitkä" &
say kansa $M "me emme pelkää pimeää. me kuljemme sen läpi" &
say huuto $M "minä en jaksa enää! antakaa minun olla" &
say loitsu $F "nouse routa, laula jää" &
say noita $F "aijai jaa" &      say joiku $M "hei jaa ho, hei loo jaa" &
say mutina $M "kuka kolkuttaa minun oveani" &
say hihi $F "hihihihihihi" &    say keiju $F "lumi, tuuli, helmi, ilo, kuu" &
# Syllables for the riffs, and lines from the Kalevala (Elias Lonnrot, 1849).
say helei $F "hei lei loo lei luu lai" &   say helei_m $M "hei lei loo lei luu lai" &
say nana $F "naa naa nuu nuu naa nee" &    say jola $M "joo la lei loo la joi" &
say hoja $F "hoi jaa hei jaa" &            say hoja_m $M "hoi jaa hei jaa" &
say vaka $M "vaka vanha väinämöinen" &     say lauloi $M "lauloi vanha väinämöinen" &
say mieleni $F "mieleni minun tekevi" &    say aivoni $F "aivoni ajattelevi" &
say louhi $F "louhi pohjolan emäntä" &     say sampo $M "sampo" &
wait
