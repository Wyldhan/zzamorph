# Demo site

A limited version of the local ZzaMorph site: word analysis and form generation, in English and Zazaki. The full service is at https://nlp.vacorpus.com.

```sh
sh build.sh                      # from the repository root: writes the .lexc files to build/
cd build
for n in verbs nouns adj closed; do for s in "" _std; do
  hfst-lexc zza_$n$s.lexc -o zza_$n$s.hfst
  hfst-invert zza_$n$s.hfst -o zza_$n${s}_inv.hfst
done; done
cd ../site && python3 server.py  # http://127.0.0.1:8765
```
