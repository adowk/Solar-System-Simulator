## installation
for å kjøre programmet må skrive pip install -r requirements.txt i terminalen
Simulation.py, Vcal.py og Main.py må være i samme mappe for at programmet kan kjøre

## informasjon
hvis du vil kjøre programmet må du kjøre i Main.py
hvis du ha lyst til å lage din egen SimulationPreset må du lage en ny function som i SimulationPresets som returnerer en sprite.Group() hvor elementene er subclassene av Body
Skriv binary_star_system() på SimulationPresets for å kjøre binary star simulation som har reproduserbar resultat

## bruk
Trykk på S knappen for å spawne en particle uten å orbite rundt en planet
venstre mus knap for å spawne en particle som orbiter rundt en planet med størst effect på den
høyre mus knap for velge en planet som particle skal orbite rundt og vise info om den
mus klikk på boksen oppe i venstre hjørne for å velge massen til particle som skal spawnes
up pil for å øke time step med 1000% down pil for å senke time step med 90%