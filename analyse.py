import os
import csv
import networkx as nx

path = os.getcwd()+'/'
quel_livre = input("Quel livre de Kaamelott ? :\n")

# Partie 0 - Preprocess & écriture CSV

full_file = open(path+"Kaamelott-Tome-"+quel_livre+".txt", "r", encoding='utf-8')
file_content = full_file.read() 

# Divise le texte en ligne et retire les lignes vides 
file_lines = file_content.splitlines()
file_lines[:] = [x for x in file_lines if x != '']

def write_in_csv(titre, contenu):
  with open(titre+'.csv',mode='w') as csv_file_w:
    writer = csv.writer(csv_file_w, delimiter=',', lineterminator = '\n')
    for couple_ou_trouple in contenu :
      writer.writerow(couple_ou_trouple)

# Partie I - Noeuds

noms_comptage = [] #  contient les couples (noms_uniques,nombres occurences)
noms_couples = [] # contient tous les couples possibles [(A,B), (A,C), (B,C) ...]
couples_comptage = [] # idem avec leur compte d'apparitions simultannées

# Comptage poids neouds dans le livre complet :
def noeuds(liste):     

  noms_trash = []
  noms_clean = []
  noms_double_clean = []

  noms_uniques = []

  # Garde les noms des personnages prenant la parole
  for i in liste : 
    if '—' in i:
      noms_trash.append(i[:i.index('—')-1])

  # Retire les (blabla) de : 'Personnage (blabla)'
  for j in noms_trash :
    if '(' in j :
      noms_clean.append(j[:j.index('(')-1])
    else :
      noms_clean.append(j)

  # 1. Omet les cas de faute de frappe : "MERLIN" != "Merlin" on retire Merlin 
  #    Omet au passage les couples avec faute de frappe : "ARTHUR Et GUENIEVRE" qui 
  # 2. Retire les cas particuliers d'erreur "—" ailleurs qu'à coté des noms : "(chantant) —" & "(parlant) Non, attendez, (chantant) —"
  #    Retire aussi les cas de faute de frappe via k[0], ex:  "1. INT. CHAMBRE D’ARTHUR — SOIR" : "—" au lieu de "-"
  for k in noms_clean :
    if (k.isupper() & k[0].isupper()) :
      noms_double_clean.append(k)
  # Remove les couples 'A ET B' s'exprimant
  for w in noms_double_clean :
    if ' ET ' in w :
      noms_double_clean.remove(w)
    
  # Liste des noms avec occurences uniques
  for m in noms_double_clean : 
    if not m in noms_uniques:
      noms_uniques.append(m) 

  return(noms_double_clean, noms_uniques)


# Construis un tableau de couples de forme [{A,B},{A,C},{B,C}] -> ensembles pratiques pour la recherche {A,B} = {B,A} et initialise aussi une liste identique pour compter les occurences de chaque edge
def couples(liste_de_strings):
  for j in range(len(liste_de_strings)):
    for k in range(j+1,len(liste_de_strings)):
      colone_1 = liste_de_strings[j]
      colone_2 = liste_de_strings[k]
      noms_couples.append({colone_1,colone_2})
      couples_comptage.append([colone_1,colone_2,0])

# Pareil mais non global pour l'appliquer par scene, pas ultra propre mais vrai casse tête de faire autrement car l'autre fct est imbriquée - de plus, {sets} au lieu de liste 
def couples_locaux(liste_de_strings): 
  couples_locaux = []
  for j in range(len(liste_de_strings)):
    for k in range(j+1,len(liste_de_strings)):
      colone_1 = liste_de_strings[j]
      colone_2 = liste_de_strings[k]
      couples_locaux.append({colone_1,colone_2})
  return couples_locaux

# Comptage des occurences de chaque nom -> fonctions noeud & couples run inside
def comptage(liste) : 
  (noms_double_clean, noms_uniques) = noeuds(liste)
  for n in noms_uniques :
    noms_comptage.append([n,noms_double_clean.count(n)])
#  print(noms_uniques)
  couples(noms_uniques)

comptage(file_lines)


# Partie II - Liens

# Découpe le texte ligné de file_lines en scènes sous forme : Tableau = [[Foo], [Scene, 1, complete], [Scene, 2, complete]]
debut_scene = 0
liste_scenes = []
for p in range(len(file_lines)):
  current_line = file_lines[p]
  if len(current_line) > 2:
    if (current_line[0].isdigit() and current_line[1]=='.') or (current_line[0].isdigit() and current_line[1].isdigit() and current_line[2]=='.') :
      liste_scenes.append([file_lines[o] for o in range(debut_scene,p)])
      debut_scene = p
# Ne pas oublier la dernière scène car on s'arrête 1 scène trop tôt avec la boucle précédent : 
liste_scenes.append([file_lines[q] for q in range(debut_scene,len(file_lines))])


# Pour chaque scène, execute la boucle de recherche de persos de la fonction "noeuds" 
# Puis, ayant trouvé les persos A, B, D, F présentes simultanéments dans chaque schène, incrémente de 1 les couples (A,B,0), (A,D,0), (A,F,0), (B,D,0) ...
for scene in liste_scenes : 
  persos_scene = noeuds(scene)[1]
#  print(persos_scene)
  couples_scenes = couples_locaux(persos_scene)
#  print(couples_scenes)
  for locaux in couples_scenes : 
    position = noms_couples.index(locaux)
#    print(position)
    couples_comptage[position][2]+=1

# Ecriture CSV
#write_in_csv('nodes', noms_comptage)
#write_in_csv('edges', couples_comptage)

# Ecriture gephx
G = nx.Graph()

# Formatage des noeuds
for i in range(len(noms_comptage)):
  G.add_nodes_from([(str(noms_comptage[i][0]),{'value':float(noms_comptage[i][1])})])

couples_comptage_gephi = [(x[0], x[1], {'value':int(x[2])}) for x in couples_comptage]
G.add_edges_from(couples_comptage_gephi)
nx.write_gexf(G,"gephi_kaamelott_tome_"+quel_livre+".gexf")

# Check final

print(couples_comptage)
print(noms_comptage)

#print(len(noms_couples))
#print(liste_scenes)
#print(noms_couples)
