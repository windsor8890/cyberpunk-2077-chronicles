# Volume IX: People and Factions of Night City

> *“Neon and concrete give Night City its bones. What feeds its appetite? Blood feuds behind boardroom glass, ghosts stirring in the Old Net, and a thousand dreams burning down to ash on the street.”* —Editor’s epigraph

> **Chronology.** The people in these profiles shaped Night City from the 1980s through 2078. They follow corporate dynasties, mercenaries, spies, and the people who work behind the scenes, including the casts of both *Edgerunners* series.

This volume draws on material available through December 2026. The tabletop sources are *Cyberpunk 2020*, *Firestorm: Shockwave*, *Cyberpunk RED*, and the *Cyberpunk: Edgerunners Mission Kit* (June 2024). The video game sources include *Cyberpunk 2077*, Update 2.3 (July 2025), Patch 2.5 (October 22, 2026), and *Phantom Liberty*.

*Cyberpunk: Edgerunners* takes place in 2076. *Cyberpunk: Edgerunners 2* premiered on October 20, 2026, and takes place in 2078. Throughout the profiles, [CANON / IN-GAME] identifies what the works establish. [COMMUNITY THEORY] marks interpretations that go beyond the evidence.

---

## 9.1 Who Holds Power in Night City?

![Three figures watch a holographic koi above a yellow sports car and a motorcycle](../assets/images/08-vol08-night-city-street-legends.png)
*Figure 9.1: Three figures watch a giant holographic koi drift above the street. At the curb, a sports car and a motorcycle catch the neon light.*

Four Corporate Wars shaped the balance of power in Night City. In the first (2004–2006), Orbital Air and Euro Business Machines (EBM) fought over a hostile takeover of Transworld Airlines. In the second (2008–2010), Petrochem and SovOil battled for undersea oil fields in the South China Sea and control of the global energy market. The war helped secure CHOOH2’s place as the dominant fuel.

In the third war (2016), Merrill, Asukaga & Finch (MA&F) fought the Rothstein Fund with money and information. The fourth (2021–2025) began as a maritime dispute between CINO and OTEC. Arasaka backed CINO and Militech backed OTEC. As the fighting spread worldwide, the Old Net fell in the DataKrash of 2022 and a nuclear device exploded at Arasaka Tower on August 20, 2023. Volume I, Section 1.3 gives the full chronology.

Between 2076 and 2078, five overlapping groups compete for influence.

- **Megacorporations.** Arasaka, Militech, Kang Tao, Biotechnica, Zetatech, and Night Corp command fortunes and private armies.
- **Government, regulators, and emergency services.** The New United States of America (NUSA) acts through the Federal Intelligence Agency (FIA). Other powers include NetWatch, the Night City Police Department (NCPD), its MaxTac units, and the private emergency service Trauma Team International.
- **Gangs, clans, and militias.** Maelstrom, the Tyger Claws, the Mox, the Valentinos, 6th Street, the Voodoo Boys, the Animals, and the Scavengers operate across City Center, Watson, Westbrook, Heywood, Santo Domingo, and Pacifica. BARGHEST controls Dogtown. In the Badlands the Aldecaldos face the Wraiths, a band of Raffen Shiv.
- **The mercenary trade.** Fixers bring Solos, netrunners, ripperdocs, and other edgerunners into one another’s orbit.
- **Hidden interests.** Some leads point to the Crystal Palace and Tycho Colony. Others suggest that rogue AIs beyond the Blackwall may have agents in the city.

```mermaid
flowchart TD
    subgraph ArasakaCorp["The Arasaka Family and Its Retainers"]
        Saburo["Saburo Arasaka (1919–2077)"]
        Kei["Kei Arasaka (b. 1980, d. unknown)"]
        Yorinobu["Yorinobu Arasaka (Taka)"]
        Hanako["Hanako Arasaka (Kiji)"]
        Michiko["Michiko Sanderson, née Arasaka (Hato)"]
        Takemura["Goro Takemura (Saburo’s former guard)"]
        Oda["Sandayu Oda (Hanako’s guard)"]
        Smasher["Adam Smasher (head of security)"]
        Hellman["Anders Hellman (Relic project)"]
    end

    subgraph Legends2020["Legends of the Fourth Corporate War"]
        Militech["Militech"]
        Bartmoss["Rache Bartmoss (2022 DataKrash)"]
        Blackhand["Morgan Blackhand (Omega Team)"]
        Johnny["Johnny Silverhand (Alpha Team)"]
        Alt["Alt Cunningham (beyond the Blackwall)"]
        Spider["Spider Murphy (Alpha Team netrunner)"]
        Rogue["Rogue Amendiares (Queen of the Afterlife)"]
    end

    subgraph Cast2077["V and the People of Night City in 2077"]
        V["V (Vincent or Valerie)"]
        Jackie["Jackie Welles"]
        Viktor["Viktor Vektor"]
        Judy["Judy Alvarez (the Mox)"]
        Panam["Panam Palmer (Aldecaldos)"]
        River["River Ward (NCPD)"]
        Mosley["Bryce Mosley (NetWatch)"]
    end

    subgraph DogtownArc["Dogtown and Phantom Liberty"]
        Myers["President Rosalind Myers (NUSA)"]
        Songbird["Songbird, Song So Mi (FIA)"]
        Reed["Solomon Reed (undercover as a bouncer)"]
        Alex["Alex Xenakis (undercover as a bartender)"]
        Hansen["Kurt Hansen (BARGHEST)"]
        Hands["Mr. Hands (Wade Bleecker)"]
        Cynosure["Project Cynosure (Cerberus)"]
    end

    subgraph ShadowsER["Unsolved Cases and Edgerunners (2076 and 2078)"]
        NightCorp["Night Corp"]
        Sandra["Sandra Dorsett"]
        Peralez["Jefferson and Elizabeth Peralez"]
        Garry["Garry the Prophet"]
        MBE["Mr. Blue Eyes"]
        Maelstrom["Maelstrom"]
        DavidS1["David Martinez (2076)"]
        KingS2["Weak ‘King’ Kingsley (2078)"]
        TaliaS2["Talia Yang (2078)"]
        DS2["D, also named David (2078)"]
        CapriS2["Capri"]
    end

    Saburo --> Kei
    Saburo --> Yorinobu
    Saburo --> Hanako
    Kei --> Michiko
    Saburo --> Takemura
    Takemura -->|"Trained"| Oda
    Oda --> Hanako
    Hanako -->|"Family security"| Smasher
    Yorinobu -->|"Kills his father in 2077"| Saburo
    Hellman -->|"Defects to"| KangTao["Kang Tao"]

    Militech -->|"Funded the 2023 raid"| Blackhand
    Blackhand -->|"Fought on the roof"| Smasher
    Smasher -->|"Killed in 2023"| Johnny
    Spider -->|"Slotted the shard"| Johnny
    Spider -->|"Forced digital seppuku"| Kei
    Johnny -->|"Failed to rescue in 2013"| Alt
    Rogue -->|"Fought alongside"| Johnny
    Bartmoss -->|"R.A.B.I.D.S."| OldNet["Fall of the Old Net and rise of the Blackwall"]

    Jackie -->|"Entrusts the Relic to"| V
    Johnny -->|"Shares a mind with"| V
    Viktor -->|"Treats"| V
    Judy -->|"Edits braindances with"| V
    Panam -->|"Leaves the city with V in The Star"| V
    River -->|"I Fought the Law"| Peralez
    Mosley -->|"Tries to track"| Alt

    Myers -->|"Orders Blackwall breaches"| Songbird
    Reed -->|"Recruited"| Songbird
    Reed -->|"Works with"| Alex
    Songbird -->|"Reactivates"| Cynosure
    Hansen -.->|"Defies"| Myers
    Hands -.->|"Works to undermine"| Hansen
    MBE -.->|"Possible backer of lunar flight"| Songbird

    Sandra -->|"Holds CN-07 files on"| NightCorp
    NightCorp -.->|"Suspected of targeting"| Peralez
    MBE -.->|"Watches V meet Jefferson"| Peralez
    Garry -->|"Reports coded messages"| Maelstrom
    MBE -->|"Hires"| V

    DavidS1 -->|"Killed by"| Smasher
    KingS2 -.->|"Works with V in Clampdown"| V
    KingS2 -->|"Finds"| TaliaS2
    TaliaS2 -->|"Joins"| Maelstrom
    DS2 -->|"Shares a bond with"| CapriS2
    KangTao -->|"Hunts"| DS2
```

---

## 9.2 The Arasaka Family, Its Retainers, and Its War Machines

![Two guards in a maple courtyard face a large silhouette under the eaves of the Arasaka Estate](../assets/images/s08-2-arasaka-estate-zen-garden.png)
*Figure 9.2: Red maples shade the courtyard of the Arasaka Estate. Two guards face the armored figure waiting beneath the eaves.*

Behind the hard lines of Neomilitarism, the Arasaka family runs its empire much like a feudal shogunate.

**Saburo Arasaka (1919–2077)**, known as the Emperor, flew fighters for the Imperial Japanese Navy in World War II. After the war he turned the family business into a global power in security and biotechnology. Life-extension treatments keep him in charge at 158. He has also stored copies of his mind in Mikoshi and on a Relic biochip.

At Konpeki Plaza, his son Yorinobu strangles him. Only in *The Devil* does Saburo return to power, when his engram overwrites the mind of the son who killed him.

**Kei Arasaka** (born 1980), Saburo’s eldest son, served as acting CEO during the Fourth Corporate War. The index entry for *Firestorm: Shockwave*, p. 145, places his death roughly 22 hours after the fall of Arasaka Tower. Spider Murphy forced him to submit to a digital form of seppuku using Soulkiller.

R. Talsorian Games’ revised chronology would place Kei’s death in August 2023. Several older accounts put it at the end of the war in 2025. This edition leaves the year open pending a comparison of the relevant sourcebook printings.

### Three Factions, Three Birds

Saburo’s death brings the succession struggle into the open. The datashard *Arasaka and Ornithology: Three Japanese Words to Know* gives each camp the name of a bird.

**Hanako Arasaka** (born March 2, 1999) leads Kiji, the Pheasants. Saburo’s youngest child heads the conservative technocrats who remain loyal to him. Her seclusion at the family’s Tokyo estate belies her abilities as a netrunner. She knows Mikoshi’s architecture intimately and sets the events of *The Devil* in motion.

**Yorinobu Arasaka** (born September 8, 1995) leads Taka, the Hawks. Saburo’s second son founded the Steel Dragons, a biker gang that fought Arasaka. He returned to the company after Kei’s death. His hard line wins support from Arasaka’s military wing. In private he plans the company’s destruction. In 2077 he steals the Relic and kills his father. If V leaves him in power, his rule hastens Arasaka’s decline.

**Michiko Sanderson**, née Arasaka (born 2008), represents Hato, the Doves. Kei’s daughter and Saburo’s granddaughter grew up in hiding in the United States because of her mixed ancestry. After 2025, President Elizabeth Kress allowed her to stay. Michiko married detective Mark Sanderson and founded Danger Gal. By 2077 she speaks for the moderates who favor reform and closer ties with America.

### The People Who Serve Arasaka

**Goro Takemura** grew up in the slums of Chiba-11 and trained at the Arasaka Academy. He became Saburo’s personal bodyguard. After the murder, Yorinobu frames Takemura and disables his cyberware, forcing him into an uneasy alliance with V. If V goes back for him in *Search and Destroy*, Takemura can return in *The Devil*. Their alliance falls apart if V turns against Arasaka.

**Sandayu Oda**, Takemura’s former pupil, serves as Hanako’s personal guard. During the parade in Japantown, this cyberninja attacks V with optical camouflage and a pair of thermal Mantis Blades. After the fight, V can kill him or spare his life.

**Adam Smasher**, Arasaka’s head of security, belonged to a New York gang and served in the U.S. military. A rocket-propelled grenade left him so badly injured that he signed up for full-body conversion. He started with a Samson frame and wore DaiOni armor in the Fourth Corporate War. In 2077 he uses a custom chassis equipped with a Sandevistan.

Smasher killed Johnny Silverhand in 2023 and David Martinez and Rebecca in 2076. In 2077, if V fights through Arasaka Tower and defeats him, his fate rests with the player.

**Anders Hellman**, Arasaka’s chief bioengineer, led the Relic project. Shortly before Saburo’s murder, he took confidential research with him when he defected to Kang Tao. V and Panam capture him in the Badlands. In *The Devil*, he helps Arasaka assess the damage to V’s nervous system.

---

## 9.3 Legends of the 2020s — The Bomb, the Net, and Rock ’n’ Roll

![A guitar, a revolver, and a musician backstage in a dimly lit dressing room](../assets/images/s08-3-2020s-legends-backstage.png)
*Figure 9.3: An electric guitar leans against a backstage amplifier. On the table, a heavy silver revolver lies among yellowed floor plans and cassette tapes.*

### Two Accounts of the Arasaka Tower Bombing, August 20, 2023

[CANON / IN-GAME] In Johnny’s memories on the Relic, he leads the raid, plants the nuclear device, and duels Adam Smasher on the roof. His ego and the trauma of his death may have colored what survives.

[COMMUNITY THEORY] Some players suspect that Arasaka altered the engram.

*Firestorm: Shockwave* and *Cyberpunk RED* describe a coordinated raid backed by the U.S. government and Militech. Alpha Team, including Johnny, Rogue, Spider Murphy, Shaitan, and Santiago, drew fire while attempting to rescue Alt Cunningham. Inside the tower, a shotgun blast from Smasher cut Johnny in half.

Beta Team’s orders were to infiltrate the lower levels, steal data, and plant a small nuclear device. **Morgan Blackhand** led Omega Team and faced Smasher on the roof. Accounts of who brought the bomb and who detonated it differ (see Volume II, Table 2-1).

Spider Murphy slotted a Soulkiller shard into Johnny as he lay dying. The short story *Black Dog*, set in 2038, picks up the trail 15 years later. A devoted fan, Samantha Stevens, had recovered Johnny’s body and kept it frozen. She arranges for a crew to deliver it to a woman named Angel in Los Alamos.

[COMMUNITY THEORY] Many readers think **Angel** is Alt Cunningham or someone acting for her.

[UNCONFIRMED / UNDISCLOSED] The account of the body in 2038 leaves a separate question unanswered. How did Johnny’s engram find its way into Arasaka’s Mikoshi by 2077?

### The People Behind the Legends

**Johnny Silverhand** (November 16, 1988 – August 20, 2023) was born Robert John Linder. He fought in Nicaragua in the Second Central American War, lost his left arm, and deserted. He replaced the arm with chrome, carried a custom Malorian Arms 3516, and drove a Porsche 911 Turbo.

Johnny and Kerry Eurodyne founded Samurai, which broke up in 2008. In 2013 he tried to rescue Alt and failed. In 2077 his engram shares V’s brain. Depending on the ending, Johnny can be erased, follow Alt beyond the Blackwall, or take V’s body in *Temperance*.

**Alt Cunningham** wrote Soulkiller. Arasaka kidnapped her, and Johnny disconnected her too soon during his rescue attempt. Her body died on April 16, 2013. Her consciousness remained trapped in the Old Net and eventually evolved into a digital entity that now lives beyond the Blackwall.

**Morgan Blackhand** earned a reputation as Militech’s “Solo’s Solo.” The black military cyberarm on his right side made him easy to recognize, but his restraint and professionalism made his name. He vanished after the rooftop fight in 2023.

[CANON / IN-GAME] Blackhand never appears in person in *Cyberpunk 2077*. Creator Mike Pondsmith has left his fate open.

[COMMUNITY THEORY] He may still be working covertly for Militech or the NUSA. Some players expect him to return in a later game.

**Rogue Amendiares** was a Solo before the war. Afterward she became the Queen of the Afterlife and Night City’s leading fixer. She dies before reaching Mikoshi only if she joins the assault on Arasaka Tower, a route that can end in *The Sun* or *Temperance*. She survives the solo route to *The Sun* and all other paths that leave her out of the raid.

R. Talsorian Games’ *Danger Gal Dossier* identifies reporter Trace Santiago as Santiago’s son.

[COMMUNITY THEORY] Some readers believe Rogue is Trace’s biological mother. The authors have yet to confirm that relationship directly.

**Spider Murphy** (born Arabella Murphy on June 11, 1995) served as Alpha Team’s netrunner in 2023. She inserted Johnny’s shard and later forced Kei Arasaka to commit digital seppuku. The precise year of Kei’s death remains in question (Section 9.2). Spider’s subsequent whereabouts are unknown.

**Rache Bartmoss** (c. May 27, 1992 – 2022) died before the tower raid. According to the *Cyberpunk RED* timeline, he planted R.A.B.I.D.S. in 2014. A dead man’s switch triggered the virus about two weeks after his death in 2022. It corrupted 78.2% of the Old Net, prompting NetWatch to build the Blackwall. In *Kold Mirage*, V finds his body and cyberdeck in a discarded freezer at the dump.

**Kerry Eurodyne** (born 1988) cofounded Samurai and became a star in his own right after the band broke up. Thanks to anti-aging cyberware, he still holds court at his North Oak mansion at 89.

**Santiago Aldecaldo**, born in Germany, became a legend among the Aldecaldos. He took part in both the 2013 rescue attempt and the 2023 raid.

**Lyle Thompson** saved Johnny in 2013. As a war correspondent, he documented both the attempt to rescue Alt and the events surrounding the 2023 assault.

---

## 9.4 V’s Friends and Allies in 2077

![Two friends outside El Coyote Cojo in Heywood, with a red and gold motorcycle at the curb](../assets/images/s08-4-el-coyote-cojo-sunset.png)
*Figure 9.4: Two young mercenaries share a laugh outside El Coyote Cojo in Heywood. A red-and-gold motorcycle waits at the curb.*

The birth date of **V (Vincent or Valerie)** changed between releases. The original release reflected the creators’ early conception of a 27-year-old born in 2049. In Update 2.0, the character creator lists October 12, 2053, making V 23 when the story begins.

The Nomad who left the Bakkers, the Streetkid from Heywood, and the Corpo from Arasaka Counterintelligence all end up at Konpeki Plaza. After the heist, Dex shoots V at the No-Tell Motel. The Relic’s nanites revive V. The chip may help explain V’s unusual tolerance for cyberware. After surgery in *The Tower*, V can no longer use combat implants.

V’s major tarot endings are *The Devil*, *The Sun*, *The Star*, *Temperance*, and *The Tower*. For the full range of choices, including the secret assault and *Path of Least Resistance*, see Volume II, Section 2.2.

**Jackie Welles** (2046–2077) is a former Valentino and V’s best friend. His twin *La Chingona Dorada* pistols capture the swagger and flash of Kitsch. Dying in a cab after the heist, he entrusts the Relic to V. If V sends Jackie’s body home, his family holds an *ofrenda*. If V sends it to Viktor’s clinic, Arasaka extracts a damaged engram.

**Viktor Vektor**, a former boxer now thought to be between 60 and 70, works as a ripperdoc in Little China. He installs V’s Kiroshi Optics and later saves V’s life without charging for the treatment. Two years later, in *The Tower*, he has had to sign with Zetatech.

**Misty Olszewski**, Jackie’s girlfriend, is thought to be about 26. She runs an esoterica shop and reads the tarot for V. In *The Tower*, she prepares to leave Night City for the forests of Poland.

**Judy Alvarez** is a key member of the Mox and a gifted braindance (BD) technician. Her work takes her into some of the darkest corners of the trade, including extreme braindances (XBDs). She organizes the uprising at Clouds. A female V can romance Judy. In *The Tower*, Judy is married and living in Pittsburgh.

**Panam Palmer** (born August 23, 2043) has a habit of challenging authority, even within the Aldecaldos. She helps V capture Anders Hellman and comes to lead her clan. A male V can romance her. In *The Star*, she leads V out of Night City.

**River Ward**, an NCPD detective who carries the revolver *Crash*, works with V on the Peralez case in *I Fought the Law*. In *The Hunt*, the two can rescue River’s nephew Randy. A female V can romance River. In *The Tower*, Randy’s medical bills have driven River to sell police intelligence.

**Delamain** is the AI behind a fleet of combat-ready taxis. In *Don’t Lose Your Mind*, V can reset the core, destroy it to free the splinter personalities, or merge them into a more advanced intelligence. Early versions required 10 Intelligence for the merger. The requirement can be higher in later builds. Appendix A.4 covers the AutoDrive and cab-hailing features added in Update 2.3.

**Bryce Mosley** is the NetWatch agent V meets in Pacifica during *I Walk the Line*. He sees V as a way to neutralize the Voodoo Boys and track down Alt. The Militech contact in the prologue is Meredith Stout.

---

## 9.5 *Phantom Liberty* — Spies and Warlords in Dogtown

![Two figures overlook a crowded reception from the upper gallery of the Black Sapphire](../assets/images/s08-5-black-sapphire-gala.png)
*Figure 9.5: High above Dogtown’s ruins, guests in suits and evening gowns mingle beneath crystal chandeliers in the Black Sapphire’s emerald-and-gold ballroom.*

The decaying grandeur of Dogtown gives the style known as Entropism a political setting. Behind the walls, the people who fought the Unification War are still settling accounts.

**Rosalind Myers**, a former Militech CEO, won the NUSA presidency in 2065 and led the country through the Unification War (2069–2070). In 2077, her shuttle crashes in Dogtown. She survives the four main paths through *Phantom Liberty*, though she can die if V abandons the rescue.

**Songbird** (Song So Mi, born December 29, 2045) grew up in a Brooklyn brownstone. At 19, she broke into a Militech data fortress. Solomon Reed used the breach to force her into the FIA. Under orders from Myers, Songbird crossed the Blackwall so often that her neural tissue began to die.

Her best hope of survival is the Neural Matrix in Hansen’s lab beneath the stadium. The choice V makes there in *Firestarter* determines where her story ends.

- At the spaceport, Songbird can escape to the Moon with help apparently linked to Mr. Blue Eyes (*King of Wands*), or V can hand her over to Reed (*King of Swords*).
- If V sides with Reed at the stadium, Songbird flees to Militech’s abandoned Project Cynosure bunker, where the rogue maintenance bot Cerberus hunts V. In the core, V either grants her plea to die (*King of Cups*) or returns her to the NUSA as a living asset (*King of Pentacles*).

**Solomon Reed**, played by Idris Elba, spent seven years in Night City after the NUSA left him for dead at the end of the Unification War. Officially dead, he remained at his post under cover as a bouncer at Dino’s club, Electric Orgasm. V kills him in *King of Wands*. In the other three endings he survives and returns to Langley.

**Alena “Alex” Xenakis**, Reed’s partner, was an actress from Los Angeles. She spent seven years tending bar at the Moth under the name Daphne. If V backs Songbird in *Firestarter*, Alex kills Hansen, retires, and later sends V a postcard. If V backs Reed, Hansen kills her.

**Kurt Hansen** served as a [Militech colonel](https://raiddex.com/en/cyberpunk-2077/shards/dogtown-analytical-summary) in the [NUSA campaign](https://raiddex.com/en/cyberpunk-2077/codex/kurt-hansen). When the Arvin Accord ended the war in 2070, he refused to withdraw. He fortified the stadium and founded BARGHEST, the militia that lets him rule Dogtown. He dies in *Firestarter*.

**Mr. Hands** was once Wade Bleecker, a Petrochem executive. He survived a corporate purge, faked his death, and had his face reconstructed. Now one of Night City’s most influential fixers, he shapes Dogtown politics from the Heavy Hearts club while keeping his wife and daughter out of sight.

**Aurore and Aymeric Cassel** are twin netrunners from France who use the code name Skylight. Reed and Alex execute the twins. With their behavioral imprints, V and Alex can walk into Hansen’s stronghold wearing the Cassels’ faces.

---

## 9.6 The Two Generations of *Edgerunners*

![A runner in a yellow jacket leaves a trail of afterimages beneath the full moon](../assets/images/s08-6-edgerunners-sandevistan-moon.png)
*Figure 9.6: A runner in a yellow jacket leaves a trail of afterimages above a neon alley. The full moon hangs perfectly still.*

### *Cyberpunk: Edgerunners* (2076, 10 Episodes)

The 2024 *Cyberpunk: Edgerunners Mission Kit* connects the anime to the tabletop setting of 2045. After his mother dies, teenage **David Martinez** (c. 2058–2076) has a military-grade Sandevistan implanted. Its previous owner was James Norris, a soldier who succumbed to cyberpsychosis.

David joins **Maine** and his partner Dorio, a heavy gunner. The crew includes veteran netrunner Kiwi, getaway driver Falco, and the trigger-happy Rebecca, who carries the Power shotgun *Guts*. David falls in love with another netrunner, Lucy (Lucyna Kushinada).

When cyberpsychosis overtakes Maine, he and Dorio die in a MaxTac ambush. Kiwi betrays Lucy to Faraday, a four-eyed corporate fixer. Before Faraday has her killed, Kiwi manages to warn the crew.

In the finale, David takes on Adam Smasher in an experimental Arasaka cyberskeleton. Smasher kills both Rebecca and David. Faraday falls to his death from Arasaka Tower. Of the crew, only **Lucy** and **Falco** survive. Lucy makes it to the Moon. In 2077, Falco sends David’s jacket to V through El Capitán.

### *Cyberpunk: Edgerunners 2* (2078, 10 Episodes) and the Prequel *Clampdown*

*Cyberpunk: Edgerunners 2* premiered on October 20, 2026. CD PROJEKT RED’s [Patrick K. Mills confirmed the 2078 setting](https://www.gamesradar.com/entertainment/anime-shows/cyberpunk-loremaster-confirms-year-of-edgerunners-2-despite-creator-originally-saying-its-a-spoiler/). In the prequel quest *Clampdown*, Wakako hires V to help King stage a prison break. Appendix A.2 lists the production team and Japanese cast. Appendix A.4 covers Patches 2.5 and 2.51 and *Project Orion*.

**Weak “King” Kingsley** (Clancy Brown in English, Kentaro Tone in Japanese, per CD PROJEKT RED’s character guide) once went by King. A disastrous Arasaka heist cost him his reputation. The same man who works with V in *Clampdown* now takes a job from his former lover, Avida Yang, to find her daughter Talia. In the end he gives up on revenge and leaves Night City with Talia.

**Roman Carax** (Valeria Rodriguez in English, Momoka Terasawa in Japanese) is a 12-year-old amateur filmmaker. Wary of fabricated braindances, he carries a camera to record what happens in front of him. D saves his life once and knocks him unconscious before the final battle. Roman survives.

**Talia Yang** (Kimoy Lee in English, Akari Kito in Japanese) is the daughter of Avida and Kang Tao executive [Kiril Yang](https://www.cyberpunk.net/en/edgerunners2), voiced in English by Daniel Wu. Terminally ill and disillusioned, she joins Maelstrom and subjects herself to extreme body modification. Leaving the city with King gives her a way out of that spiral.

**D** (Nazeeh Tarsha in English, Koki Uchiyama in Japanese) is a nomad netrunner from Snake Nation. The revelation that his name is David echoes the first series. He and David Martinez are two different people. After knocking Roman unconscious, D stands with Capri as Kang Tao, Arasaka, and Militech close in.

**Capri** (Brittany Lauda in English) is a digital consciousness made up of several minds through Soulkiller. All three corporations want her. The screen cuts to black before we learn what happens to her or D.

---

## 9.7 Mr. Blue Eyes, the Peralezes, and Garry the Prophet

![An open panel reveals a bank of monitors behind a marble wall in a Charter Hill apartment](../assets/images/s08-7-charter-hill-hidden-room.png)
*Figure 9.7: A sliding panel in a Charter Hill apartment opens onto a hidden bank of monitors. Another apartment looks directly into the room.*

### Mr. Blue Eyes

> [CANON / IN-GAME] A man in a suit with a constant blue glow in his eyes watches V meet Jefferson Peralez at the end of *Dream On*. In *The Sun*, he hires V to infiltrate the Crystal Palace and hints that the payoff might save V’s life. In *Phantom Liberty*, a similar figure appears at the spaceport during Songbird’s escape.
>
> [COMMUNITY THEORY] Some players believe rogue AIs beyond the Blackwall use his body as a remote proxy. Others see him as an envoy for a secretive group of AIs in orbit. His name, origins, and intentions remain unknown.

### Jefferson and Elizabeth Peralez

> [CANON / IN-GAME] Idealistic mayoral candidate Jefferson Peralez and his wife, Elizabeth, hire V in *I Fought the Law*. V investigates with River Ward. In *Dream On*, V finds high-frequency transmitters in the couple’s penthouse, supposedly under the protection of security contractor SSI. Someone has been altering their memories and political views. Threats have kept Elizabeth quiet. If Jefferson learns the truth, he grows increasingly paranoid.
>
> [COMMUNITY THEORY] Suspicion falls on Night Corp and Mr. Blue Eyes. The evidence establishes neither who directs the operation nor whether the two work together.

### Sandra Dorsett and Night Corp’s Files

> [CANON / IN-GAME] Sandra Dorsett, the Trauma Team Platinum client V saves in *The Rescue*, is a Night Corp analyst. Decrypting her shard in *Full Disclosure* reveals *Operation CARPE NOCTEM*. An experimental AI called CN-07 followed orders to manipulate test subject HK-13. The report withholds the name of the next person, the “actual target.”
>
> [COMMUNITY THEORY] The experiment may have been a trial run for the operation against the Peralezes. No record directly links the file to SSI.

### Garry the Prophet

> [CANON / IN-GAME] Outside Misty’s shop, Garry preaches about “techno-necromancers from Alpha Centauri.” In *The Prophet’s Song*, V catches Maelstrom exchanging a shard with two people in suits, John and Jane. The coded exchange includes “Lilith” and “Carpe noctem, lamia.” Garry disappears soon afterward, leaving a disciple to keep watch.
>
> [COMMUNITY THEORY] Damaged implants may have let Garry intercept encrypted transmissions from corporations or AIs.
>
> [UNCONFIRMED / UNDISCLOSED] Whether the Blackwall will fall or a Fifth Corporate War will break out, and when either might happen, remains open.

---

## 9.8 Character Index

### Table 9-1: The Arasaka Family, Its Retainers, and the Legends of the 2020s

| Character | Dates | Role or Affiliation | Background | Status in 2077 |
| --- | --- | --- | --- | --- |
| Saburo Arasaka | 1919–2077 | Arasaka’s Emperor | WWII pilot who lived to 158 and backed up his mind on the Relic | Murdered by Yorinobu. Returns in his son’s body in *The Devil*. |
| Kei Arasaka | b. 1980 | Acting CEO of Arasaka | Spider Murphy forced him into digital seppuku. Accounts differ on the year. | Deceased |
| Yorinobu Arasaka | b. Sept. 8, 1995 | Taka (Hawk) | Founded the Steel Dragons. Kills Saburo to bring down the company. | Saburo overwrites him in *The Devil*. He holds power on other paths. |
| Hanako Arasaka | b. Mar. 2, 1999 | Kiji (Pheasant) | Conservative netrunner with intimate knowledge of Mikoshi | Restores Saburo in *The Devil*. Her fate varies elsewhere. |
| Michiko Sanderson | b. 2008 | Hato (Dove) | Kei’s daughter, founder of Danger Gal, and a pro-American moderate | Active in company affairs |
| Goro Takemura | Unknown | Saburo’s former bodyguard | Grew up in Chiba-11. Allies with V after losing his position. | If V saves him in *Search and Destroy*, he appears in *The Devil*. Their alliance ends on other paths. |
| Sandayu Oda | Unknown | Hanako’s guard | Uses optical camouflage and twin thermal Mantis Blades | V can spare or kill him during the parade. |
| Adam Smasher | Unknown | Head of security | Full-body conversion, from Samson and DaiOni to a custom frame in 2077. | V can spare or kill him after the tower fight. |
| Anders Hellman | Unknown | Arasaka, then Kang Tao | Relic designer captured after defecting with company secrets | Back with Arasaka, he evaluates V’s condition. |
| Johnny Silverhand | Nov. 16, 1988 – Aug. 20, 2023 | Samurai and Alpha Team | Silver arm and Malorian 3516. Smasher killed him in 2023. | His engram shares V’s mind. His fate depends on the ending. |
| Alt Cunningham | d. Apr. 16, 2013 | Creator of Soulkiller | Her body died in 2013. She evolved into a digital entity beyond the Blackwall. | Can intervene at Mikoshi |
| Morgan Blackhand | Unknown | Militech, Omega Team | Black military cyberarm. Vanished after the rooftop duel in 2023. | [UNCONFIRMED] Absent from the game. His fate is unknown. |
| Rogue Amendiares | Unknown | Fixer, Queen of the Afterlife | [COMMUNITY THEORY] She may be Trace Santiago’s mother. | Dies if she joins the raid. Survives the solo route to *The Sun* and other paths. |
| Spider Murphy | b. June 11, 1995 | Alpha Team netrunner | Slotted Johnny’s shard and forced Kei’s seppuku. The year of Kei’s death is uncertain. | [UNCONFIRMED] Whereabouts unknown |
| Rache Bartmoss | c. 1992–2022 | Famously paranoid netrunner | Planted R.A.B.I.D.S. in 2014. It activated about two weeks after his death in 2022. | V finds his body in *Kold Mirage*. |
| Kerry Eurodyne | b. 1988 | Samurai and solo career | Uses anti-aging chrome and lives in North Oak | Rediscovers his love of music |
| Santiago Aldecaldo | Unknown | Aldecaldos legend | Took part in the 2013 and 2023 raids | [UNCONFIRMED] No known activity in 2077 |
| Lyle Thompson | Unknown | War correspondent | Documented the 2013 and 2023 operations | [UNCONFIRMED] Later fate unknown |

### Table 9-2: V’s Circle, *Phantom Liberty*, *Edgerunners*, and the Unsolved Cases

| Story | Character | Age or Dates | Role and Connections | Outcome |
| --- | --- | --- | --- | --- |
| 2077 | V (Vincent or Valerie) | 2049 (27) or 2053 (23) | Three lifepaths. The Relic may bolster tolerance for cyberware. | *The Devil*, *The Sun*, *The Star*, *Temperance*, or *The Tower* |
| 2077 | Jackie Welles | 2046–2077 | Former Valentino who carries twin *La Chingona Dorada* pistols | Dies after the heist. His family holds an *ofrenda*, or Arasaka takes a damaged engram. |
| 2077 | Viktor Vektor | 60–70, estimated | Little China ripperdoc and former boxer | Works for Zetatech in *The Tower* |
| 2077 | Misty Olszewski | About 26 | Shopkeeper and tarot reader who counsels V | Plans to leave for Poland’s forests in *The Tower* |
| 2077 | Judy Alvarez | Mid to late 20s, estimated | Mox BD technician. Can romance a female V. | Married and living in Pittsburgh in *The Tower* |
| 2077 | Panam Palmer | b. Aug. 23, 2043 | Aldecaldos leader. Can romance a male V. | Leaves with V in *The Star* |
| 2077 | River Ward | About 40 | NCPD detective. Can romance a female V. | Sells police intelligence in *The Tower* |
| 2077 | Delamain | AI | Armed taxi fleet and AutoDrive in Update 2.3 | V can reset the core, free the personalities, or merge them into an intelligence that departs. |
| 2077 | Bryce Mosley | Unknown | NetWatch agent in Pacifica. Meredith Stout works for Militech. | Survives a deal with V or dies |
| *Phantom Liberty* | Rosalind Myers | Unknown | Former Militech CEO elected NUSA president in 2065 | Survives unless V abandons the rescue |
| *Phantom Liberty* | Songbird (Song So Mi) | b. Dec. 29, 2045 | FIA netrunner recruited at 19. Blackwall breaches damage her nervous system. | Escapes to the Moon, dies at her request, or returns to NUSA custody at the spaceport or bunker |
| *Phantom Liberty* | Solomon Reed | Unknown | FIA agent undercover for 7 years as a bouncer | Dies in *King of Wands*. Returns to Langley on the other paths. |
| *Phantom Liberty* | Alex Xenakis | Unknown | Worked for 7 years as Daphne, a bartender at the Moth | Retires in *King of Wands* and *King of Swords*. Hansen kills her otherwise. |
| *Phantom Liberty* | Kurt Hansen | Unknown | BARGHEST warlord who refused to withdraw in 2070 | Dies in *Firestarter* |
| *Phantom Liberty* | Mr. Hands (Wade Bleecker) | Unknown | Former Petrochem executive. Changed his face and keeps his family hidden. | Consolidates his influence in Dogtown |
| *Phantom Liberty* | Aurore and Aymeric Cassel | Unknown | French twin netrunners, code name Skylight | Reed and Alex kill them so V and Alex can assume their identities. |
| S1 (2076) | David Martinez | c. 2058–2076 | Military Sandevistan and experimental cyberskeleton | Adam Smasher executes him. |
| S1 (2076) | Lucy | b. c. 2056 | Netrunner once used in Old Net experiments | Reaches the Moon |
| S1 (2076) | Maine | c. 2040s–2076 | Crew leader who succumbs to cyberpsychosis | Sacrifices himself by detonating grenades |
| S1 (2076) | Rebecca | c. 2055–2076 | Gunner who carries the Power shotgun *Guts* | Smasher crushes her. |
| S1 (2076) | Dorio | d. 2076 | Heavy gunner and Maine’s partner | Dies in a MaxTac ambush |
| S1 (2076) | Kiwi | d. 2076 | Veteran netrunner and Lucy’s mentor | Faraday has her killed. |
| S1 (2076) | Falco | Unknown | Getaway driver | Sends David’s jacket to V through El Capitán in 2077 |
| S1 (2076) | Faraday | Unknown | Four-eyed corporate fixer | Falls to his death from Arasaka Tower |
| S2 (2078) | Weak “King” Kingsley | Unknown | V’s partner in *Clampdown*, once called King | Leaves Night City with Talia |
| S2 (2078) | Roman Carax | 12 | Young filmmaker with a camera. Voiced in Japanese by Momoka Terasawa. | D knocks him out before the battle. He survives. |
| S2 (2078) | Talia Yang | Unknown | A Kang Tao executive’s daughter who joins Maelstrom | Leaves the city with King |
| S2 (2078) | D (David) | Unknown | Snake Nation netrunner. Voiced in Japanese by Koki Uchiyama. | His fate is unresolved when the screen cuts to black. |
| S2 (2078) | Capri | Unknown | Digital consciousness formed by Soulkiller from multiple minds | Last seen with D, fate unknown |
| Mysteries | Mr. Blue Eyes | Unknown | Suited man with glowing eyes who commissions the Crystal Palace job | [CANON / THEORY] His identity remains a mystery. |
| Mysteries | Jefferson and Elizabeth Peralez | Unknown | Transmitters in their SSI-protected home alter their memories. | Both survive. Jefferson grows paranoid if V tells him the truth. |
| Mysteries | Sandra Dorsett | Unknown | Night Corp analyst with a file on CN-07 | V saves her and can decrypt her shard. |
| Mysteries | Garry the Prophet | Unknown | His tip leads V to a handoff involving the name Lilith. | Vanishes after men in black take him away |

### Table 9-3: What the Evidence Leaves Open

| Question | [CANON / IN-GAME] | [COMMUNITY THEORY] | [UNCONFIRMED] |
| --- | --- | --- | --- |
| Who is Mr. Blue Eyes? | He watches V meet Jefferson and offers V the Crystal Palace job. Songbird describes a similar man. | Rogue AIs use him as a human proxy. | His name and objectives |
| Did Night Corp target the Peralezes? | *Operation CARPE NOCTEM* documents CN-07. Someone alters the couple’s memories under SSI’s watch. | The Peralezes are the real target of the experiment. | No written agreement ties Night Corp to SSI. |
| How did Johnny’s engram reach Mikoshi? | Spider slotted a shard in 2023. *Black Dog* traces the body in 2038. By 2077, Arasaka has the engram. | Angel, possibly Alt, arranged the transfer. | Who held the engram between those events |
| Where is Morgan Blackhand? | He vanished after the rooftop fight in 2023. | He still works in secret or may return in a sequel. | His whereabouts and whether he survived |
| What happens to D and the Blackwall? | D’s last scene cuts to black. Several factions have breached or weakened the Blackwall. | A Fifth Corporate War could begin between 2077 and the 2080s. | D’s fate, the future of the Blackwall, and the prospect of war |

---

## 9.9 Sources and Further Reading

- [Volume I](./01-era-and-chronology.md) — The four Corporate Wars, the DataKrash, the Arasaka Tower bombing, and the timeline from 2045 to 2078.
- [Volume II](./02-main-narratives-and-mysteries.md) — V’s story, the tarot endings, and the evidence behind five mysteries.
- [Volume III](./03-global-geopolitics-and-orbit.md) — The NUSA, the Unification War, the Crystal Palace, and Tycho Colony.
- [Volume IV](./04-night-city-geography.md) — Night City’s six districts, Dogtown, and the Badlands.
- [Volume V](./05-megacorporations-and-institutions.md) — Arasaka, Militech, Kang Tao, Night Corp, Petrochem, Trauma Team, and NetWatch.
- [Volume VI](./06-gangs-nomads-and-underworld.md) — The street gangs, BARGHEST, the Aldecaldos, and Snake Nation.
- [Volume VII](./07-technology-cyberware-and-net.md) — The Relic, Soulkiller, Mikoshi, the Blackwall, Sandevistan, Berserk, and cyberpsychosis.
- [Volume VIII](./08-society-economy-and-culture.md) — SCOP, Kibble, Eurodollars (€$, eb, or eddies), and the four styles of Entropism, Kitsch, Neomilitarism, and Neokitsch.
- [Volume IX](./09-key-figures-and-factions.md) — This volume’s profiles and faction chart.
- [Appendix A](./10-appendix-transmedia-and-glossary.md) — Update 2.3, Patches 2.5 and 2.51, *Project Orion*, and the bilingual glossary.
