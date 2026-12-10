Scriptname ElSecretoDeVasco_AcademyController extends Quest
{Subrama jugable Academia Pionero: Cualificacion Cientifica (4 practicas reales + encargos rotativos hasta desbloquear Ingenieria de puestos Rango 1 y retomar el Acto II).}

Group ReferencesAndItems
	Quest Property Act2Quest Auto Mandatory
	ReferenceAlias Property Alias_Vasco Auto Mandatory
	ReferenceAlias Property Alias_LodgeBench Auto Mandatory
	MiscObject Property ItemCredits Auto Mandatory
	MiscObject Property ResAdaptiveFrame Auto Mandatory
	MiscObject Property ResZeroWire Auto Mandatory
EndGroup

Int TimerSkillPoll = 60
Bool bMenuBusy = False
Bool bReplayBusy = False
Bool bGraduating = False
SpaceshipReference LastRegisteredShip = None
ReferenceAlias PlayerShipAliasRef = None
Location LastScannedPlanetLoc = None
Float fLastScanTime = 0.0

Int iScanCount = 0
Int iMineCount = 0
Int iSolScans = 0
Int iNarionScans = 0
Int iWeaponModCount = 0
Int iSuitChemCount = 0
Int iBatchCraftCount = 0
Int iContractType = 1
Int iContractProg = 0
Int iContractsCompleted = 0
Int iLastGagarinResSum = -1
Int iLastTitanResSum = -1

Bool bNotifiedGagarinArrival = False
Bool bNotifiedSolArrival = False
Bool bNotifiedNarionArrival = False
Bool bNotifiedCheyenneArrival = False
Bool bNotifiedTitanArrival = False
Bool bHintedWrongPlanetP1 = False
Bool bHintedP2Systems = False
Bool bHintedCheyenne = False
Bool bHintedTitan = False
Bool bP3WaitingMats = False
Bool bP4WaitingMats = False
Bool bBriefedLodgeP3 = False
Bool bBriefedLodgeP4 = False
Bool bGavePracticeEon = False
Bool bCloseTransceiverNow = False

Perk PerkOutpostEng = None
Perk PerkSurveying = None
Perk PerkGeology = None
Perk PerkResearchMethods = None
Perk PerkAstrodynamics = None
Perk PerkMedicine = None
Perk PerkScanning = None
Perk PerkWeaponEng = None
Perk PerkSpacesuitDesign = None
Perk PerkBotany = None
Perk PerkZoology = None

Location LocGagarin = None
Location LocSol = None
Location LocNarion = None
Location LocCheyenne = None
Location LocTitan = None
Location LocJemison = None
Location LocLodge = None

Planet PlanetGagarin = None
Planet PlanetTitan = None

Form WeapEon = None
Form ResLead = None
Form ResIron = None
Form ResAluminum = None
Form ResNickel = None
Form ResFiberMisc = None
Form ResFiberComp = None
Form ResSealantMisc = None
Form ResSealantComp = None
Form ResChlorine = None
Form ResChlorosilanes = None
Form ResWater = None
Form ResTitanium = None
Form ResTungsten = None

Keyword KwdInorgCommon = None
Keyword KwdInorgUncommon = None
Keyword KwdInorgRare = None
Keyword KwdInorgExotic = None
Keyword KwdInorgUnique = None
Keyword KwdSolid = None
Keyword KwdGas = None
Keyword KwdLiquid = None
Keyword KwdOrganic = None
Keyword KwdFlora = None
Keyword KwdFauna = None
Keyword KwdFloraInorganic = None
Keyword KwdFloraOrganic = None
Keyword KwdFloraSolid = None
Keyword KwdFloraGas = None
Keyword KwdFloraLiquid = None

Event OnInit()
	RegisterAcademyEvents()
	EnsureMarkersFilled()
	If IsAcademyActive()
		StartTimer(2.0, TimerSkillPoll)
	EndIf
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	RegisterAcademyEvents()
	EnsureMarkersFilled()
	If GetStage() >= 100 && !IsCompleted()
		CompleteQuest()
	EndIf
	If IsAcademyActive()
		SyncObjectivesForCurrentStage()
		StartTimer(2.0, TimerSkillPoll)
		CheckSkillGraduation()
		CheckLodgeWorkshopGuidance(True)
	EndIf
EndEvent

Function ResolveForms()
	If !PerkOutpostEng
		PerkOutpostEng = Game.GetFormFromFile(0x002C59E0, "Starfield.esm") as Perk
	EndIf
	If !PerkSurveying
		PerkSurveying = Game.GetFormFromFile(0x0027CBC1, "Starfield.esm") as Perk
	EndIf
	If !PerkGeology
		PerkGeology = Game.GetFormFromFile(0x002CE29F, "Starfield.esm") as Perk
	EndIf
	If !PerkResearchMethods
		PerkResearchMethods = Game.GetFormFromFile(0x002C555C, "Starfield.esm") as Perk
	EndIf
	If !PerkAstrodynamics
		PerkAstrodynamics = Game.GetFormFromFile(0x002C5560, "Starfield.esm") as Perk
	EndIf
	If !PerkMedicine
		PerkMedicine = Game.GetFormFromFile(0x002CE2DF, "Starfield.esm") as Perk
	EndIf
	If !PerkScanning
		PerkScanning = Game.GetFormFromFile(0x002CFCB1, "Starfield.esm") as Perk
	EndIf
	If !PerkWeaponEng
		PerkWeaponEng = Game.GetFormFromFile(0x002C890C, "Starfield.esm") as Perk
	EndIf
	If !PerkSpacesuitDesign
		PerkSpacesuitDesign = Game.GetFormFromFile(0x0027CBC3, "Starfield.esm") as Perk
	EndIf
	If !PerkBotany
		PerkBotany = Game.GetFormFromFile(0x002C5557, "Starfield.esm") as Perk
	EndIf
	If !PerkZoology
		PerkZoology = Game.GetFormFromFile(0x002C5552, "Starfield.esm") as Perk
	EndIf
	If !KwdInorgCommon
		KwdInorgCommon = Game.GetFormFromFile(0x0016B569, "Starfield.esm") as Keyword
	EndIf
	If !KwdInorgUncommon
		KwdInorgUncommon = Game.GetFormFromFile(0x0004248C, "Starfield.esm") as Keyword
	EndIf
	If !KwdInorgRare
		KwdInorgRare = Game.GetFormFromFile(0x0004248D, "Starfield.esm") as Keyword
	EndIf
	If !KwdInorgExotic
		KwdInorgExotic = Game.GetFormFromFile(0x0004248E, "Starfield.esm") as Keyword
	EndIf
	If !KwdInorgUnique
		KwdInorgUnique = Game.GetFormFromFile(0x0004248F, "Starfield.esm") as Keyword
	EndIf
	If !KwdSolid
		KwdSolid = Game.GetFormFromFile(0x00299549, "Starfield.esm") as Keyword
	EndIf
	If !KwdGas
		KwdGas = Game.GetFormFromFile(0x00299548, "Starfield.esm") as Keyword
	EndIf
	If !KwdLiquid
		KwdLiquid = Game.GetFormFromFile(0x0029954A, "Starfield.esm") as Keyword
	EndIf
	If !KwdOrganic
		KwdOrganic = Game.GetFormFromFile(0x002C5A95, "Starfield.esm") as Keyword
	EndIf
	If !KwdFlora
		KwdFlora = Game.GetFormFromFile(0x0006FDB2, "Starfield.esm") as Keyword
	EndIf
	If !KwdFauna
		KwdFauna = Game.GetFormFromFile(0x0006FDB3, "Starfield.esm") as Keyword
	EndIf
	If !KwdFloraInorganic
		KwdFloraInorganic = Game.GetFormFromFile(0x00222E04, "Starfield.esm") as Keyword
	EndIf
	If !KwdFloraOrganic
		KwdFloraOrganic = Game.GetFormFromFile(0x00222E03, "Starfield.esm") as Keyword
	EndIf
	If !KwdFloraSolid
		KwdFloraSolid = Game.GetFormFromFile(0x002C3B5B, "Starfield.esm") as Keyword
	EndIf
	If !KwdFloraGas
		KwdFloraGas = Game.GetFormFromFile(0x002C3B59, "Starfield.esm") as Keyword
	EndIf
	If !KwdFloraLiquid
		KwdFloraLiquid = Game.GetFormFromFile(0x002C3B5A, "Starfield.esm") as Keyword
	EndIf
	If !LocGagarin
		LocGagarin = Game.GetFormFromFile(0x0001AB25, "Starfield.esm") as Location
	EndIf
	If !LocSol
		LocSol = Game.GetFormFromFile(0x00061527, "Starfield.esm") as Location
	EndIf
	If !LocNarion
		LocNarion = Game.GetFormFromFile(0x000615B0, "Starfield.esm") as Location
	EndIf
	If !LocCheyenne
		LocCheyenne = Game.GetFormFromFile(0x00061572, "Starfield.esm") as Location
	EndIf
	If !LocTitan
		LocTitan = Game.GetFormFromFile(0x0001B762, "Starfield.esm") as Location
	EndIf
	If !LocJemison
		LocJemison = Game.GetFormFromFile(0x0001AB29, "Starfield.esm") as Location
	EndIf
	If !LocLodge
		LocLodge = Game.GetFormFromFile(0x0027C8ED, "Starfield.esm") as Location
	EndIf
	If !WeapEon
		WeapEon = Game.GetFormFromFile(0x000476C4, "Starfield.esm")
	EndIf
	If !ResLead
		ResLead = Game.GetFormFromFile(0x00005568, "Starfield.esm")
	EndIf
	If !ResIron
		ResIron = Game.GetFormFromFile(0x0000556E, "Starfield.esm")
	EndIf
	If !ResAluminum
		ResAluminum = Game.GetFormFromFile(0x0000557D, "Starfield.esm")
	EndIf
	If !ResNickel
		ResNickel = Game.GetFormFromFile(0x00005572, "Starfield.esm")
	EndIf
	If !ResFiberMisc
		ResFiberMisc = Game.GetFormFromFile(0x000055AF, "Starfield.esm")
	EndIf
	If !ResFiberComp
		ResFiberComp = Game.GetFormFromFile(0x00077821, "Starfield.esm")
	EndIf
	If !ResSealantMisc
		ResSealantMisc = Game.GetFormFromFile(0x000055CC, "Starfield.esm")
	EndIf
	If !ResSealantComp
		ResSealantComp = Game.GetFormFromFile(0x0007782D, "Starfield.esm")
	EndIf
	If !ResChlorine
		ResChlorine = Game.GetFormFromFile(0x0000557C, "Starfield.esm")
	EndIf
	If !ResChlorosilanes
		ResChlorosilanes = Game.GetFormFromFile(0x0000557E, "Starfield.esm")
	EndIf
	If !ResWater
		ResWater = Game.GetFormFromFile(0x00005591, "Starfield.esm")
	EndIf
	If !ResTitanium
		ResTitanium = Game.GetFormFromFile(0x0000556D, "Starfield.esm")
	EndIf
	If !ResTungsten
		ResTungsten = Game.GetFormFromFile(0x0000556B, "Starfield.esm")
	EndIf
	If !PlanetGagarin
		PlanetGagarin = Game.GetFormFromFile(0x0005E311, "Starfield.esm") as Planet
	EndIf
	If !PlanetTitan
		PlanetTitan = Game.GetFormFromFile(0x0005DEC5, "Starfield.esm") as Planet
	EndIf
EndFunction

Function ForceFillRefAlias(Int aiAliasId, Int aiFormId)
	ReferenceAlias ra = GetAlias(aiAliasId) as ReferenceAlias
	If !ra
		Return
	EndIf
	ObjectReference cur = ra.GetReference()
	If !cur || cur.GetFormID() != aiFormId
		ObjectReference r = Game.GetFormFromFile(aiFormId, "Starfield.esm") as ObjectReference
		If r
			ra.ForceRefTo(r)
		EndIf
	EndIf
EndFunction

Function ClearRefAlias(Int aiAliasId)
	ReferenceAlias ra = GetAlias(aiAliasId) as ReferenceAlias
	If ra && ra.GetReference()
		ra.Clear()
	EndIf
EndFunction

Function EnsureMarkersFilled()
	Actor v = Alias_Vasco.GetActorReference()
	If !v
		ActorBase vb = Game.GetFormFromFile(0x000057BB, "Starfield.esm") as ActorBase
		If vb
			v = vb.GetUniqueActor()
		EndIf
	EndIf
	If Alias_Vasco && !Alias_Vasco.GetReference() && v
		Alias_Vasco.ForceRefTo(v)
	EndIf
	Int st = GetStage()
	ClearRefAlias(1)
	ClearRefAlias(2)
	ClearRefAlias(3)
	ClearRefAlias(4)
	ClearRefAlias(5)
	ClearRefAlias(6)
	ClearRefAlias(7)
	ClearRefAlias(8)
	ClearRefAlias(9)
	ClearRefAlias(10)
	If st == 10
		ForceFillRefAlias(2, 0x001A1C3E)
	ElseIf st == 20
		If iSolScans < 3
			ForceFillRefAlias(3, 0x0024E1D7)
		EndIf
		If iNarionScans < 2
			ForceFillRefAlias(4, 0x0013D2E4)
		EndIf
	ElseIf st == 30
		If iWeaponModCount < 2
			ForceFillRefAlias(5, 0x00110FB4)
		EndIf
		If iSuitChemCount < 1
			ForceFillRefAlias(6, 0x0011B754)
		EndIf
		If bP3WaitingMats
			ForceFillRefAlias(9, 0x0005FA9E)
			ForceFillRefAlias(10, 0x001874B4)
		EndIf
	ElseIf st == 40
		ForceFillRefAlias(1, 0x00110FB4)
		If bP4WaitingMats
			ForceFillRefAlias(9, 0x0005FA9E)
			ForceFillRefAlias(10, 0x001874B4)
		EndIf
	ElseIf st == 50
		If iContractType == 1
			ForceFillRefAlias(7, 0x002BACFB)
		ElseIf iContractType == 2
			ForceFillRefAlias(8, 0x002957BE)
		Else
			ForceFillRefAlias(1, 0x00110FB4)
		EndIf
	EndIf
EndFunction

Bool Function NeedsAliasMigration()
	Return (GetAlias(2) as ReferenceAlias) == None \
		|| (GetAlias(3) as ReferenceAlias) == None \
		|| (GetAlias(4) as ReferenceAlias) == None \
		|| (GetAlias(7) as ReferenceAlias) == None \
		|| (GetAlias(8) as ReferenceAlias) == None \
		|| (GetAlias(9) as ReferenceAlias) == None \
		|| (GetAlias(10) as ReferenceAlias) == None
EndFunction

Int[] Function ExportMigrationState()
	Int[] snap = new Int[11]
	snap[0] = GetStage()
	snap[1] = iScanCount
	snap[2] = iMineCount
	snap[3] = iSolScans
	snap[4] = iNarionScans
	snap[5] = iWeaponModCount
	snap[6] = iSuitChemCount
	snap[7] = iBatchCraftCount
	snap[8] = iContractType
	snap[9] = iContractProg
	snap[10] = iContractsCompleted
	Return snap
EndFunction

Function RestoreMigrationState(Int[] aiState)
	ResolveForms()
	RegisterAcademyEvents()
	EnsureMarkersFilled()
	If !aiState || aiState.Length < 11
		Return
	EndIf
	Int st = aiState[0]
	iScanCount = aiState[1]
	iMineCount = aiState[2]
	iSolScans = aiState[3]
	iNarionScans = aiState[4]
	iWeaponModCount = aiState[5]
	iSuitChemCount = aiState[6]
	iBatchCraftCount = aiState[7]
	iContractType = aiState[8]
	If iContractType < 1 || iContractType > 3
		iContractType = 1
	EndIf
	iContractProg = aiState[9]
	iContractsCompleted = aiState[10]
	iLastGagarinResSum = -1
	iLastTitanResSum = -1
	If st >= 10 && st < 100
		SetStage(st)
		SyncObjectivesForCurrentStage()
		Self.SetActive(True)
		StartTimer(2.0, TimerSkillPoll)
		Debug.Notification("Vasco: Marcadores estelares de la Academia actualizados.")
		CheckLodgeWorkshopGuidance(True)
	ElseIf st >= 100
		SetStage(st)
	EndIf
EndFunction

Function RegisterAcademyEvents()
	Actor p = Game.GetPlayer()
	If p
		RegisterForRemoteEvent(p, "OnPlayerLoadGame")
		RegisterForRemoteEvent(p, "OnLocationChange")
		RegisterForRemoteEvent(p, "OnHomeShipSet")
		RegisterForRemoteEvent(p, "OnPlayerScannedObject")
		RegisterForRemoteEvent(p, "OnItemAdded")
		AddInventoryEventFilter(None)
		RegisterForRemoteEvent(p, "OnPlayerCraftItem")
		RegisterForRemoteEvent(p, "OnPlayerModArmorWeapon")
	EndIf
	SQ_PlayerShipScript sqShip = Game.GetFormFromFile(0x000174A2, "Starfield.esm") as SQ_PlayerShipScript
	If sqShip && sqShip.PlayerShip && PlayerShipAliasRef != sqShip.PlayerShip
		If PlayerShipAliasRef
			UnregisterForRemoteEvent(PlayerShipAliasRef, "OnShipScan")
			UnregisterForRemoteEvent(PlayerShipAliasRef, "OnShipGravJump")
		EndIf
		PlayerShipAliasRef = sqShip.PlayerShip
	EndIf
	If PlayerShipAliasRef
		RegisterForRemoteEvent(PlayerShipAliasRef, "OnShipScan")
		RegisterForRemoteEvent(PlayerShipAliasRef, "OnShipGravJump")
	EndIf
	RegisterShipEvents(Game.GetPlayerHomeSpaceShip())
EndFunction

Function RegisterShipEvents(SpaceshipReference akShip)
	If LastRegisteredShip && LastRegisteredShip != akShip
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipGravJump")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipScan")
	EndIf
	LastRegisteredShip = akShip
	If akShip
		RegisterForRemoteEvent(akShip, "OnShipGravJump")
		RegisterForRemoteEvent(akShip, "OnShipScan")
	EndIf
EndFunction

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterShipEvents(akShip)
EndEvent

Actor Function GetVascoActor()
	Return Alias_Vasco.GetActorReference()
EndFunction

Bool Function IsAcademyActive()
	Int st = GetStage()
	Return st >= 10 && st < 100
EndFunction

Bool Function HasOutpostEngineering()
	ResolveForms()
	If !PerkOutpostEng
		Return True
	EndIf
	Actor p = Game.GetPlayer()
	Return p && p.HasPerk(PerkOutpostEng)
EndFunction

Bool Function IsInorganicResource(Form akBaseItem)
	If !akBaseItem
		Return False
	EndIf
	ResolveForms()
	Return (KwdInorgCommon && akBaseItem.HasKeyword(KwdInorgCommon)) \
		|| (KwdInorgUncommon && akBaseItem.HasKeyword(KwdInorgUncommon)) \
		|| (KwdInorgRare && akBaseItem.HasKeyword(KwdInorgRare)) \
		|| (KwdInorgExotic && akBaseItem.HasKeyword(KwdInorgExotic)) \
		|| (KwdInorgUnique && akBaseItem.HasKeyword(KwdInorgUnique)) \
		|| (KwdSolid && akBaseItem.HasKeyword(KwdSolid)) \
		|| (KwdGas && akBaseItem.HasKeyword(KwdGas)) \
		|| (KwdLiquid && akBaseItem.HasKeyword(KwdLiquid))
EndFunction

Bool Function IsOrganicResource(Form akBaseItem)
	If !akBaseItem
		Return False
	EndIf
	ResolveForms()
	Return (KwdOrganic && akBaseItem.HasKeyword(KwdOrganic)) \
		|| (KwdFlora && akBaseItem.HasKeyword(KwdFlora)) \
		|| (KwdFauna && akBaseItem.HasKeyword(KwdFauna))
EndFunction

Bool Function IsLocInTree(Location akLoc, Location akParent)
	If !akLoc || !akParent
		Return False
	EndIf
	If akLoc == akParent || akParent.IsChild(akLoc)
		Return True
	EndIf
	Location[] parents = akLoc.GetParentLocations()
	If parents
		Int i = 0
		While i < parents.Length
			If parents[i] == akParent
				Return True
			EndIf
			i += 1
		EndWhile
	EndIf
	Return False
EndFunction

Bool Function IsScanInSystem(Location aPlanet, Location akSystemLoc)
	If !akSystemLoc
		Return False
	EndIf
	If aPlanet
		If IsLocInTree(aPlanet, akSystemLoc)
			Return True
		EndIf
		Planet pl = aPlanet.GetCurrentPlanet()
		If pl && IsLocInTree(pl.GetLocation(), akSystemLoc)
			Return True
		EndIf
	EndIf
	Actor p = Game.GetPlayer()
	If p && p.IsInLocation(akSystemLoc)
		Return True
	EndIf
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship && ship.IsInLocation(akSystemLoc)
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsPlayerOnPlanet(Location akLoc, Planet akPlanet)
	Actor p = Game.GetPlayer()
	If !p
		Return False
	EndIf
	ResolveForms()
	If akLoc && p.IsInLocation(akLoc)
		Return True
	EndIf
	Planet curP = p.GetCurrentPlanet()
	If curP
		If akPlanet && curP == akPlanet
			Return True
		EndIf
		If akLoc && IsLocInTree(curP.GetLocation(), akLoc)
			Return True
		EndIf
	EndIf
	Return False
EndFunction

Bool Function IsFieldHarvestSource(ObjectReference akSource)
	If !akSource
		Return True
	EndIf
	ResolveForms()
	If (KwdFloraInorganic && akSource.HasKeyword(KwdFloraInorganic)) \
		|| (KwdFloraSolid && akSource.HasKeyword(KwdFloraSolid)) \
		|| (KwdFloraGas && akSource.HasKeyword(KwdFloraGas)) \
		|| (KwdFloraLiquid && akSource.HasKeyword(KwdFloraLiquid)) \
		|| (KwdFloraOrganic && akSource.HasKeyword(KwdFloraOrganic))
		Return True
	EndIf
	Actor deadHost = akSource as Actor
	If deadHost && deadHost.IsDead()
		Return True
	EndIf
	Return False
EndFunction

Function BringVascoClose(Float afMaxDist = 10.0)
	Actor p = Game.GetPlayer()
	Actor vasco = GetVascoActor()
	If !p || !vasco || p.IsInSpace()
		Return
	EndIf
	Float d = vasco.GetDistance(p)
	If !vasco.Is3DLoaded() || vasco.GetParentCell() != p.GetParentCell() || d > afMaxDist || d < 0.0
		vasco.MoveTo(p, 1.5, 1.5, 0.0, False)
		vasco.EvaluatePackage()
		Utility.Wait(0.35)
		Return
	EndIf
	vasco.EvaluatePackage()
EndFunction

Function SpeakAcademyTopic(Int aiTopicFid)
	Actor vasco = GetVascoActor()
	Topic t = Game.GetFormFromFile(aiTopicFid, "ElSecretoDeVasco.esm") as Topic
	If !vasco || !t
		Return
	EndIf
	Actor p = Game.GetPlayer()
	If p && !p.IsInSpace()
		Float d = vasco.GetDistance(p)
		If !vasco.Is3DLoaded() || vasco.GetParentCell() != p.GetParentCell() || d > 40.0 || d < 0.0
			vasco.MoveTo(p, 2.0, 2.0, 0.0, False)
			vasco.EvaluatePackage()
			Utility.Wait(0.35)
		EndIf
	EndIf
	Int w = 0
	While (vasco.IsTalking() || (p && p.IsTalking())) && w < 96
		Utility.Wait(0.25)
		w += 1
	EndWhile
	If w > 0
		Utility.Wait(0.15)
	EndIf
	Bool nearPlayer = p && !p.IsInSpace() && vasco.Is3DLoaded() && vasco.GetParentCell() == p.GetParentCell()
	If nearPlayer
		Float dSpeak = vasco.GetDistance(p)
		nearPlayer = (dSpeak >= 0.0 && dSpeak <= 8.0)
	EndIf
	If nearPlayer || !p
		vasco.Say(t, None, True)
	Else
		p.Say(t, vasco, True)
	EndIf
EndFunction

Bool Function WaitForVascoLine(Actor akVasco, Float afMaxSec)
	Int ticks = 0
	While ticks < 4 && IsAcademyActive()
		Utility.Wait(0.25)
		ticks += 1
	EndWhile
	If !IsAcademyActive()
		Return False
	EndIf
	Actor p = Game.GetPlayer()
	Int maxTicks = (afMaxSec / 0.25) as Int
	While ((akVasco && akVasco.IsTalking()) || (p && p.IsTalking())) && ticks < maxTicks && IsAcademyActive()
		Utility.Wait(0.25)
		ticks += 1
	EndWhile
	Return IsAcademyActive()
EndFunction

Function SyncObjectivesForCurrentStage()
	EnsureMarkersFilled()
	Int st = GetStage()
	If st > 10
		If IsObjectiveDisplayed(10)
			SetObjectiveCompleted(10, True)
			SetObjectiveDisplayed(10, False)
		EndIf
		If IsObjectiveDisplayed(11)
			SetObjectiveCompleted(11, True)
			SetObjectiveDisplayed(11, False)
		EndIf
	EndIf
	If st > 20
		If IsObjectiveDisplayed(20)
			SetObjectiveCompleted(20, True)
			SetObjectiveDisplayed(20, False)
		EndIf
		If IsObjectiveDisplayed(21)
			SetObjectiveCompleted(21, True)
			SetObjectiveDisplayed(21, False)
		EndIf
	EndIf
	If st > 30
		If IsObjectiveDisplayed(30)
			SetObjectiveCompleted(30, True)
			SetObjectiveDisplayed(30, False)
		EndIf
		If IsObjectiveDisplayed(31)
			SetObjectiveCompleted(31, True)
			SetObjectiveDisplayed(31, False)
		EndIf
		If IsObjectiveDisplayed(35)
			SetObjectiveDisplayed(35, False)
		EndIf
		If IsObjectiveDisplayed(36)
			SetObjectiveDisplayed(36, False)
		EndIf
	EndIf
	If st > 40
		If IsObjectiveDisplayed(40)
			SetObjectiveCompleted(40, True)
			SetObjectiveDisplayed(40, False)
		EndIf
		If IsObjectiveDisplayed(45)
			SetObjectiveDisplayed(45, False)
		EndIf
		If IsObjectiveDisplayed(46)
			SetObjectiveDisplayed(46, False)
		EndIf
	EndIf
	If st == 10
		If iScanCount < 6 && !IsObjectiveDisplayed(10)
			SetObjectiveDisplayed(10, True, True)
		EndIf
		If iMineCount < 10 && !IsObjectiveDisplayed(11)
			SetObjectiveDisplayed(11, True, True)
		EndIf
	ElseIf st == 20
		If iSolScans < 3 && !IsObjectiveDisplayed(20)
			SetObjectiveDisplayed(20, True, True)
		EndIf
		If iNarionScans < 2 && !IsObjectiveDisplayed(21)
			SetObjectiveDisplayed(21, True, True)
		EndIf
	ElseIf st == 30
		If iWeaponModCount < 2
			SetObjectiveDisplayed(30, True, True)
		EndIf
		If iSuitChemCount < 1
			SetObjectiveDisplayed(31, True, True)
		EndIf
		If bP3WaitingMats
			SetObjectiveDisplayed(35, True, False)
			SetObjectiveDisplayed(36, True, False)
		Else
			SetObjectiveDisplayed(35, False)
			SetObjectiveDisplayed(36, False)
		EndIf
	ElseIf st == 40
		SetObjectiveDisplayed(40, True, True)
		If bP4WaitingMats
			SetObjectiveDisplayed(45, True, False)
			SetObjectiveDisplayed(46, True, False)
		Else
			SetObjectiveDisplayed(45, False)
			SetObjectiveDisplayed(46, False)
		EndIf
	ElseIf st == 50
		If !IsObjectiveDisplayed(50)
			SetObjectiveDisplayed(50, True, False)
		EndIf
		Int objId = 50 + iContractType
		SetObjectiveDisplayed(objId, True, True)
	EndIf
	If IsAcademyActive() && !Self.IsActive()
		Self.SetActive(True)
	EndIf
EndFunction

Function StartAcademySubbranch()
	ResolveForms()
	RegisterAcademyEvents()
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	Int st = GetStage()
	If st >= 10 && st < 100
		SyncObjectivesForCurrentStage()
		Self.SetActive(True)
		StartTimer(2.0, TimerSkillPoll)
		Return
	EndIf

	iScanCount = 0
	iMineCount = 0
	iSolScans = 0
	iNarionScans = 0
	iWeaponModCount = 0
	iSuitChemCount = 0
	iBatchCraftCount = 0
	iContractType = 1
	iContractProg = 0
	iContractsCompleted = 0
	iLastGagarinResSum = -1
	iLastTitanResSum = -1
	bNotifiedGagarinArrival = False
	bNotifiedSolArrival = False
	bNotifiedNarionArrival = False
	bNotifiedCheyenneArrival = False
	bNotifiedTitanArrival = False
	bHintedWrongPlanetP1 = False
	bHintedP2Systems = False
	bHintedCheyenne = False
	bHintedTitan = False
	bP3WaitingMats = False
	bP4WaitingMats = False
	bBriefedLodgeP3 = False
	bBriefedLodgeP4 = False
	bGavePracticeEon = False
	bGraduating = False

	SetStage(10)
	EnsureMarkersFilled()
	SetObjectiveDisplayed(10, True, True)
	SetObjectiveDisplayed(11, True, True)
	Self.SetActive(True)
	StartTimer(2.0, TimerSkillPoll)

	BringVascoClose(10.0)
	Message mIntro = Game.GetFormFromFile(0x00000C00, "ElSecretoDeVasco.esm") as Message
	If mIntro
		mIntro.Show()
	EndIf

	SpeakAcademyTopic(0x00000C31)
	If WaitForVascoLine(GetVascoActor(), 24.0)
		SpeakAcademyTopic(0x00000C32)
	EndIf
EndFunction

Function CheckSkillGraduation()
	If !IsAcademyActive() || bGraduating
		Return
	EndIf
	If HasOutpostEngineering()
		GraduateAcademy()
	EndIf
EndFunction

Function GraduateAcademy()
	If bGraduating
		Return
	EndIf
	bGraduating = True
	CancelTimer(TimerSkillPoll)

	Int st = GetStage()
	If st < 100
		SetObjectiveCompleted(10, True)
		SetObjectiveCompleted(11, True)
		SetObjectiveCompleted(20, True)
		SetObjectiveCompleted(21, True)
		SetObjectiveCompleted(30, True)
		SetObjectiveCompleted(31, True)
		SetObjectiveDisplayed(35, False)
		SetObjectiveDisplayed(36, False)
		SetObjectiveCompleted(40, True)
		SetObjectiveDisplayed(45, False)
		SetObjectiveDisplayed(46, False)
		SetObjectiveDisplayed(50, False)
		SetObjectiveDisplayed(51, False)
		SetObjectiveDisplayed(52, False)
		SetObjectiveDisplayed(53, False)
		SetStage(100)
	EndIf
	EnsureMarkersFilled()
	Self.SetActive(False)
	CompleteQuest()

	Actor p = Game.GetPlayer()
	If p && ItemCredits
		p.AddItem(ItemCredits, 2000, False)
	EndIf
	Game.RewardPlayerXP(500, True)

	Message mGrad = Game.GetFormFromFile(0x00000C08, "ElSecretoDeVasco.esm") as Message
	If mGrad
		mGrad.Show()
	EndIf

	BringVascoClose(8.0)
	SpeakAcademyTopic(0x00000A6F)
	Int w = 0
	Actor vasco = GetVascoActor()
	Utility.Wait(1.0)
	While vasco && vasco.IsTalking() && w < 52
		Utility.Wait(0.25)
		w += 1
	EndWhile

	bGraduating = False
	ElSecretoDeVasco_Act2Controller act2 = Act2Quest as ElSecretoDeVasco_Act2Controller
	If act2
		act2.OnAcademyGraduated()
	EndIf
EndFunction

Function GrantPracticeReward(Int aiBaseXP, Int aiPerLevelXP, Int aiCredits)
	Actor p = Game.GetPlayer()
	Int lvl = 1
	If p
		lvl = p.GetLevel()
		If lvl < 1
			lvl = 1
		EndIf
		If ItemCredits && aiCredits > 0
			p.AddItem(ItemCredits, aiCredits, False)
		EndIf
	EndIf
	Int totalXP = aiBaseXP + (lvl * aiPerLevelXP)
	Game.RewardPlayerXP(totalXP, True)
EndFunction

Function CompletePractice1()
	If GetStage() != 10
		Return
	EndIf
	iLastGagarinResSum = -1
	SetObjectiveCompleted(10, True)
	SetObjectiveCompleted(11, True)
	SetObjectiveDisplayed(10, False)
	SetObjectiveDisplayed(11, False)
	GrantPracticeReward(450, 90, 1500)
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	SetStage(20)
	EnsureMarkersFilled()
	SetObjectiveDisplayed(20, True, True)
	SetObjectiveDisplayed(21, True, True)
	Self.SetActive(True)
	SpeakAcademyTopic(0x00000C33)
EndFunction

Function CompletePractice2()
	If GetStage() != 20
		Return
	EndIf
	SetObjectiveCompleted(20, True)
	SetObjectiveCompleted(21, True)
	SetObjectiveDisplayed(20, False)
	SetObjectiveDisplayed(21, False)
	GrantPracticeReward(550, 105, 2000)
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	bP3WaitingMats = False
	bBriefedLodgeP3 = False
	SetStage(30)
	EnsureMarkersFilled()
	SetObjectiveDisplayed(30, True, True)
	SetObjectiveDisplayed(31, True, True)
	Self.SetActive(True)
	CheckLodgeWorkshopGuidance(False)
	SpeakAcademyTopic(0x00000C34)
EndFunction

Function CompletePractice3()
	If GetStage() != 30
		Return
	EndIf
	bP3WaitingMats = False
	SetObjectiveCompleted(30, True)
	SetObjectiveCompleted(31, True)
	SetObjectiveDisplayed(30, False)
	SetObjectiveDisplayed(31, False)
	SetObjectiveDisplayed(35, False)
	SetObjectiveDisplayed(36, False)
	GrantPracticeReward(600, 115, 2000)
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	bP4WaitingMats = False
	bBriefedLodgeP4 = False
	SetStage(40)
	EnsureMarkersFilled()
	SetObjectiveDisplayed(40, True, True)
	Self.SetActive(True)
	CheckLodgeWorkshopGuidance(False)
	SpeakAcademyTopic(0x00000C35)
EndFunction

Function CompletePractice4()
	If GetStage() != 40
		Return
	EndIf
	bP4WaitingMats = False
	SetObjectiveCompleted(40, True)
	SetObjectiveDisplayed(40, False)
	SetObjectiveDisplayed(45, False)
	SetObjectiveDisplayed(46, False)
	GrantPracticeReward(650, 120, 2500)
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	iContractType = 1
	iContractProg = 0
	SetStage(50)
	EnsureMarkersFilled()
	SetObjectiveDisplayed(50, True, False)
	SetObjectiveDisplayed(51, True, True)
	Self.SetActive(True)
	SpeakAcademyTopic(0x00000C36)
EndFunction

Function CompleteRotatingContract()
	If GetStage() != 50
		Return
	EndIf
	iContractsCompleted += 1
	GrantPracticeReward(400, 95, 1500)
	If HasOutpostEngineering()
		GraduateAcademy()
		Return
	EndIf
	Int oldObj = 50 + iContractType
	SetObjectiveDisplayed(oldObj, False)
	iContractType += 1
	If iContractType > 3
		iContractType = 1
	EndIf
	iContractProg = 0
	iLastTitanResSum = -1
	EnsureMarkersFilled()
	Int newObj = 50 + iContractType
	SetObjectiveDisplayed(newObj, True, True)
	Self.SetActive(True)
	SpeakAcademyTopic(0x00000C37)
EndFunction

Int Function GetGagarinInorganicCount(Actor akPlayer)
	If !akPlayer
		Return 0
	EndIf
	ResolveForms()
	Int total = 0
	If ResLead
		total += akPlayer.GetItemCount(ResLead)
	EndIf
	If ResChlorine
		total += akPlayer.GetItemCount(ResChlorine)
	EndIf
	If ResChlorosilanes
		total += akPlayer.GetItemCount(ResChlorosilanes)
	EndIf
	If ResWater
		total += akPlayer.GetItemCount(ResWater)
	EndIf
	Return total
EndFunction

Int Function GetTitanInorganicCount(Actor akPlayer)
	If !akPlayer
		Return 0
	EndIf
	ResolveForms()
	Int total = 0
	If ResTitanium
		total += akPlayer.GetItemCount(ResTitanium)
	EndIf
	If ResTungsten
		total += akPlayer.GetItemCount(ResTungsten)
	EndIf
	If ResLead
		total += akPlayer.GetItemCount(ResLead)
	EndIf
	If ResWater
		total += akPlayer.GetItemCount(ResWater)
	EndIf
	Return total
EndFunction

Function PollFieldMineralDelta()
	Actor p = Game.GetPlayer()
	If !p || p.IsInInterior()
		Return
	EndIf
	Int st = GetStage()
	If st == 10 && iMineCount < 10 && IsPlayerOnPlanet(LocGagarin, PlanetGagarin)
		Int curG = GetGagarinInorganicCount(p)
		If iLastGagarinResSum < 0
			iLastGagarinResSum = curG
		ElseIf curG > iLastGagarinResSum
			Int deltaG = curG - iLastGagarinResSum
			iLastGagarinResSum = curG
			iMineCount += deltaG
			Int shownG = iMineCount
			If shownG > 10
				shownG = 10
			EndIf
			Debug.Notification("Gagarin (Geologia): " + shownG + " / 10 minerales")
			If iMineCount >= 10
				SetObjectiveCompleted(11, True)
			EndIf
			If iScanCount >= 6 && iMineCount >= 10
				CompletePractice1()
			EndIf
		ElseIf curG < iLastGagarinResSum
			iLastGagarinResSum = curG
		EndIf
	ElseIf st == 50 && iContractType == 2 && iContractProg < 10 && IsPlayerOnPlanet(LocTitan, PlanetTitan)
		Int curT = GetTitanInorganicCount(p)
		If iLastTitanResSum < 0
			iLastTitanResSum = curT
		ElseIf curT > iLastTitanResSum
			Int deltaT = curT - iLastTitanResSum
			iLastTitanResSum = curT
			iContractProg += deltaT
			If iContractProg > 10
				iContractProg = 10
			EndIf
			Debug.Notification("Encargo Titan (Mineria): " + iContractProg + " / 10")
			If iContractProg >= 10
				CompleteRotatingContract()
			EndIf
		ElseIf curT < iLastTitanResSum
			iLastTitanResSum = curT
		EndIf
	EndIf
EndFunction

Int Function GetContainerResCount(ObjectReference akRef, Form akMisc, Form akComp)
	If !akRef
		Return 0
	EndIf
	Int n1 = 0
	If akMisc
		n1 = akRef.GetItemCount(akMisc)
	EndIf
	Int n2 = 0
	If akComp
		n2 = akRef.GetComponentCount(akComp)
	EndIf
	If n2 > n1
		Return n2
	EndIf
	Return n1
EndFunction

Int Function GetResourceTotal(Form akMisc, Form akComp = None)
	ResolveForms()
	Int total = GetContainerResCount(Game.GetPlayer(), akMisc, akComp)
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship
		total += GetContainerResCount(ship, akMisc, akComp)
	EndIf
	Return total
EndFunction

Int Function GetPractice4Need()
	Int rem = 20 - iBatchCraftCount
	If rem < 1
		rem = 1
	EndIf
	Return rem
EndFunction

Bool Function HasPractice3Kit()
	ResolveForms()
	If iWeaponModCount < 2
		Int pb = GetResourceTotal(ResLead)
		Int al = GetResourceTotal(ResAluminum)
		Int ni = GetResourceTotal(ResNickel)
		If pb < 1 || al < 1 || ni < 1
			Return False
		EndIf
	EndIf
	Int needSeal = 0
	If iWeaponModCount < 2
		needSeal += 1
	EndIf
	If iSuitChemCount < 1
		needSeal += 1
		Int fib = GetResourceTotal(ResFiberMisc, ResFiberComp)
		If fib < 1
			Return False
		EndIf
	EndIf
	If needSeal > 0 && GetResourceTotal(ResSealantMisc, ResSealantComp) < needSeal
		Return False
	EndIf
	Return True
EndFunction

Bool Function HasPractice4Kit()
	ResolveForms()
	Int need = GetPractice4Need()
	Return GetResourceTotal(ResIron) >= need && GetResourceTotal(ResAluminum) >= need
EndFunction

Function CheckLodgeWorkshopGuidance(Bool abAllowVoice = False)
	ResolveForms()
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf
	Bool inLodge = LocLodge && p.IsInLocation(LocLodge)
	Int st = GetStage()
	If st == 30
		If inLodge
			BringVascoClose(4.0)
			If !bGavePracticeEon && WeapEon && p.GetItemCount(WeapEon) == 0
				p.AddItem(WeapEon, 1, False)
				bGavePracticeEon = True
				Debug.Notification("Vasco te entrega una pistola Eon de practicas para el taller.")
			EndIf
		EndIf
		Bool ok3 = HasPractice3Kit()
		If !ok3
			Bool newlyPaused3 = !bP3WaitingMats
			bP3WaitingMats = True
			EnsureMarkersFilled()
			SetObjectiveDisplayed(35, True, False)
			SetObjectiveDisplayed(36, True, False)
			If inLodge && !bBriefedLodgeP3
				bBriefedLodgeP3 = True
				Message m3m = Game.GetFormFromFile(0x00000C09, "ElSecretoDeVasco.esm") as Message
				If m3m
					m3m.Show(GetResourceTotal(ResLead) as Float, GetResourceTotal(ResAluminum) as Float, GetResourceTotal(ResNickel) as Float, GetResourceTotal(ResFiberMisc, ResFiberComp) as Float, GetResourceTotal(ResSealantMisc, ResSealantComp) as Float)
				EndIf
				SpeakAcademyTopic(0x00000C38)
			ElseIf abAllowVoice && newlyPaused3
				SpeakAcademyTopic(0x00000C38)
			EndIf
		Else
			If bP3WaitingMats
				bP3WaitingMats = False
				SetObjectiveDisplayed(35, False)
				SetObjectiveDisplayed(36, False)
				EnsureMarkersFilled()
				If !inLodge
					Debug.Notification("Materiales de taller completos: regresa al sotano de La Logia.")
				EndIf
			EndIf
			If inLodge && !bBriefedLodgeP3
				bBriefedLodgeP3 = True
				SpeakAcademyTopic(0x00000C39)
			EndIf
		EndIf
	ElseIf st == 40
		If inLodge
			BringVascoClose(4.0)
		EndIf
		Bool ok4 = HasPractice4Kit()
		If !ok4
			Bool newlyPaused4 = !bP4WaitingMats
			bP4WaitingMats = True
			EnsureMarkersFilled()
			SetObjectiveDisplayed(45, True, False)
			SetObjectiveDisplayed(46, True, False)
			If inLodge && !bBriefedLodgeP4
				bBriefedLodgeP4 = True
				Int need4 = GetPractice4Need()
				Message m4m = Game.GetFormFromFile(0x00000C0A, "ElSecretoDeVasco.esm") as Message
				If m4m
					m4m.Show(GetResourceTotal(ResIron) as Float, need4 as Float, GetResourceTotal(ResAluminum) as Float, need4 as Float)
				EndIf
				SpeakAcademyTopic(0x00000C3A)
			ElseIf abAllowVoice && newlyPaused4
				SpeakAcademyTopic(0x00000C3A)
			EndIf
		ElseIf bP4WaitingMats
			bP4WaitingMats = False
			SetObjectiveDisplayed(45, False)
			SetObjectiveDisplayed(46, False)
			EnsureMarkersFilled()
			If !inLodge
				Debug.Notification("Hierro y Aluminio listos: fabrica los Marcos dinamicos en La Logia o tu puesto.")
			EndIf
		EndIf
	EndIf
EndFunction

Event OnTimer(Int aiTimerID)
	If aiTimerID == TimerSkillPoll && IsAcademyActive()
		PollFieldMineralDelta()
		Int stT = GetStage()
		If stT == 30 || stT == 40
			CheckLodgeWorkshopGuidance(False)
		EndIf
		CheckSkillGraduation()
		If IsAcademyActive()
			StartTimer(2.0, TimerSkillPoll)
		EndIf
	EndIf
EndEvent

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	If !IsAcademyActive() || !akNewLoc
		Return
	EndIf
	ResolveForms()
	Int st = GetStage()
	If st == 10 && !bNotifiedGagarinArrival && IsLocInTree(akNewLoc, LocGagarin)
		bNotifiedGagarinArrival = True
		Debug.Notification("Gagarin: escanea 6 muestras (flora/fauna/vetas) y mina 10 minerales.")
	ElseIf st == 20
		If !bNotifiedSolArrival && IsLocInTree(akNewLoc, LocSol)
			bNotifiedSolArrival = True
			Debug.Notification("Sistema Sol: abre el Mapa Estelar y escanea 3 cuerpos (Luna, Marte, Titan) [LB].")
		ElseIf !bNotifiedNarionArrival && IsLocInTree(akNewLoc, LocNarion)
			bNotifiedNarionArrival = True
			Debug.Notification("Sistema Narion: escanea 2 cuerpos desde orbita (Andraphon, Kreet) [LB].")
		EndIf
	ElseIf (st == 30 || st == 40) && IsLocInTree(akNewLoc, LocLodge)
		CheckLodgeWorkshopGuidance(True)
	ElseIf st == 50
		If iContractType == 1 && !bNotifiedCheyenneArrival && IsLocInTree(akNewLoc, LocCheyenne)
			bNotifiedCheyenneArrival = True
			Debug.Notification("Sistema Cheyenne: escanea 3 cuerpos desde orbita (Akila, Montara Luna, Codos).")
		ElseIf iContractType == 2 && !bNotifiedTitanArrival && IsLocInTree(akNewLoc, LocTitan)
			bNotifiedTitanArrival = True
			Debug.Notification("Luna Titan: extrae 10 minerales (Ti, W, Pb, Agua) o escanea vetas.")
		EndIf
	EndIf
EndEvent

Event Actor.OnPlayerScannedObject(Actor akSender, ObjectReference akScannedRef)
	ResolveForms()
	Int st = GetStage()
	If st == 10 && iScanCount < 6
		If IsPlayerOnPlanet(LocGagarin, PlanetGagarin)
			iScanCount += 1
			Debug.Notification("Gagarin (Sondeo): " + iScanCount + " / 6 muestras")
			If iScanCount >= 6
				SetObjectiveCompleted(10, True)
			EndIf
			If iScanCount >= 6 && iMineCount >= 10
				CompletePractice1()
			EndIf
		ElseIf !bHintedWrongPlanetP1
			bHintedWrongPlanetP1 = True
			Debug.Notification("Vasco: La Practica 1 esta marcada en Gagarin (Alfa Centauri).")
		EndIf
	ElseIf st == 50 && iContractType == 2 && iContractProg < 10
		If IsPlayerOnPlanet(LocTitan, PlanetTitan)
			iContractProg += 3
			If iContractProg > 10
				iContractProg = 10
			EndIf
			Debug.Notification("Encargo Titan (Sondeo): " + iContractProg + " / 10")
			If iContractProg >= 10
				CompleteRotatingContract()
			EndIf
		ElseIf !bHintedTitan
			bHintedTitan = True
			Debug.Notification("Vasco: Este encargo esta marcado en la luna Titan (Sistema Sol).")
		EndIf
	EndIf
EndEvent

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer, int aiTransferReason)
	If akSender != Game.GetPlayer() || aiItemCount <= 0
		Return
	EndIf
	ResolveForms()
	Int st = GetStage()
	If st == 10 && IsFieldHarvestSource(akSourceContainer) && IsPlayerOnPlanet(LocGagarin, PlanetGagarin)
		If iMineCount < 10 && IsInorganicResource(akBaseItem)
			iLastGagarinResSum = GetGagarinInorganicCount(Game.GetPlayer())
			iMineCount += aiItemCount
			Int shown = iMineCount
			If shown > 10
				shown = 10
			EndIf
			Debug.Notification("Gagarin (Geologia): " + shown + " / 10 minerales")
			If iMineCount >= 10
				SetObjectiveCompleted(11, True)
			EndIf
			If iScanCount >= 6 && iMineCount >= 10
				CompletePractice1()
			EndIf
		ElseIf iScanCount < 6 && IsOrganicResource(akBaseItem)
			iScanCount += 1
			Debug.Notification("Gagarin (Muestra organica): " + iScanCount + " / 6")
			If iScanCount >= 6
				SetObjectiveCompleted(10, True)
			EndIf
			If iScanCount >= 6 && iMineCount >= 10
				CompletePractice1()
			EndIf
		EndIf
	ElseIf st == 30 && bP3WaitingMats
		CheckLodgeWorkshopGuidance(False)
	ElseIf st == 40
		If akSourceContainer == None && (akBaseItem == ResAdaptiveFrame || akBaseItem == ResZeroWire)
			iBatchCraftCount += aiItemCount
			Int shownBatch = iBatchCraftCount
			If shownBatch > 20
				shownBatch = 20
			EndIf
			Debug.Notification("Lote industrial (Marcos dinamicos): " + shownBatch + " / 20")
			If iBatchCraftCount >= 20
				CompletePractice4()
			EndIf
		ElseIf bP4WaitingMats
			CheckLodgeWorkshopGuidance(False)
		EndIf
	ElseIf st == 50 && iContractType == 2 && iContractProg < 10 && IsFieldHarvestSource(akSourceContainer) && IsInorganicResource(akBaseItem)
		If IsPlayerOnPlanet(LocTitan, PlanetTitan)
			iLastTitanResSum = GetTitanInorganicCount(Game.GetPlayer())
			iContractProg += aiItemCount
			If iContractProg > 10
				iContractProg = 10
			EndIf
			Debug.Notification("Encargo Titan (Mineria): " + iContractProg + " / 10")
			If iContractProg >= 10
				CompleteRotatingContract()
			EndIf
		EndIf
	ElseIf st == 50 && iContractType == 3 && akSourceContainer == None && iContractProg < 15 && (akBaseItem == ResAdaptiveFrame || akBaseItem == ResZeroWire)
		iContractProg += aiItemCount
		If iContractProg > 15
			iContractProg = 15
		EndIf
		Debug.Notification("Encargo Taller (La Logia): " + iContractProg + " / 15")
		If iContractProg >= 15
			CompleteRotatingContract()
		EndIf
	EndIf
EndEvent

Function HandleShipGravJump(Location aDestination, Int aState)
	If aState != 2
		Return
	EndIf
	ResolveForms()
	Int st = GetStage()
	If st == 20 && aDestination
		If !bNotifiedSolArrival && IsLocInTree(aDestination, LocSol)
			bNotifiedSolArrival = True
			Debug.Notification("Sistema Sol: escanea 3 cuerpos desde orbita (Luna, Marte, Titan) [LB].")
		ElseIf !bNotifiedNarionArrival && IsLocInTree(aDestination, LocNarion)
			bNotifiedNarionArrival = True
			Debug.Notification("Sistema Narion: escanea 2 cuerpos desde orbita (Andraphon, Kreet) [LB].")
		EndIf
	ElseIf st == 50 && iContractType == 1 && !bNotifiedCheyenneArrival && IsLocInTree(aDestination, LocCheyenne)
		bNotifiedCheyenneArrival = True
		Debug.Notification("Sistema Cheyenne: escanea 3 cuerpos (Akila, Montara Luna, Codos) [LB].")
	EndIf
EndFunction

Function HandleShipScan(Location aPlanet)
	ResolveForms()
	Float now = Utility.GetCurrentRealTime()
	If aPlanet && aPlanet == LastScannedPlanetLoc && (now - fLastScanTime) < 1.5
		Return
	EndIf
	If aPlanet
		LastScannedPlanetLoc = aPlanet
		fLastScanTime = now
	EndIf
	Int st = GetStage()
	If st == 20
		Bool inSol = IsScanInSystem(aPlanet, LocSol)
		Bool inNarion = IsScanInSystem(aPlanet, LocNarion)
		If inSol && iSolScans < 3
			iSolScans += 1
			Debug.Notification("Sistema Sol (Escaneo orbital): " + iSolScans + " / 3 cuerpos")
			If iSolScans >= 3
				SetObjectiveCompleted(20, True)
				SetObjectiveDisplayed(20, False)
				EnsureMarkersFilled()
			EndIf
			If iSolScans >= 3 && iNarionScans >= 2
				CompletePractice2()
			EndIf
		ElseIf inNarion && iNarionScans < 2
			iNarionScans += 1
			Debug.Notification("Sistema Narion (Escaneo orbital): " + iNarionScans + " / 2 cuerpos")
			If iNarionScans >= 2
				SetObjectiveCompleted(21, True)
				SetObjectiveDisplayed(21, False)
				EnsureMarkersFilled()
			EndIf
			If iSolScans >= 3 && iNarionScans >= 2
				CompletePractice2()
			EndIf
		ElseIf !inSol && !inNarion && !bHintedP2Systems
			bHintedP2Systems = True
			Debug.Notification("Vasco: Practica 2 requiere escanear 3 cuerpos en Sol y 2 en Narion.")
		EndIf
	ElseIf st == 50 && iContractType == 1 && iContractProg < 3
		If IsScanInSystem(aPlanet, LocCheyenne)
			iContractProg += 1
			Debug.Notification("Encargo Cheyenne (Orbital): " + iContractProg + " / 3")
			If iContractProg >= 3
				CompleteRotatingContract()
			EndIf
		ElseIf !bHintedCheyenne
			bHintedCheyenne = True
			Debug.Notification("Vasco: Este encargo orbital esta marcado en el sistema Cheyenne (Akila).")
		EndIf
	EndIf
EndFunction

Event ReferenceAlias.OnShipGravJump(ReferenceAlias akSender, Location aDestination, int aState)
	HandleShipGravJump(aDestination, aState)
EndEvent

Event ReferenceAlias.OnShipScan(ReferenceAlias akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	HandleShipScan(aPlanet)
EndEvent

Event SpaceshipReference.OnShipGravJump(SpaceshipReference akSender, Location aDestination, int aState)
	HandleShipGravJump(aDestination, aState)
EndEvent

Event SpaceshipReference.OnShipScan(SpaceshipReference akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	HandleShipScan(aPlanet)
EndEvent

Event Actor.OnPlayerModArmorWeapon(Actor akSender, Form akBaseObject, ObjectMod akModBaseObject)
	Int st = GetStage()
	If st == 30
		If iWeaponModCount < 2
			iWeaponModCount += 1
			Debug.Notification("Talleres (Armas/Equipo): " + iWeaponModCount + " / 2")
			If iWeaponModCount >= 2
				SetObjectiveCompleted(30, True)
				SetObjectiveDisplayed(30, False)
				EnsureMarkersFilled()
			EndIf
		ElseIf iSuitChemCount < 1
			iSuitChemCount += 1
			Debug.Notification("Talleres (Traje/Farmacia): 1 / 1")
			SetObjectiveCompleted(31, True)
			SetObjectiveDisplayed(31, False)
			EnsureMarkersFilled()
		EndIf
		If iWeaponModCount >= 2 && iSuitChemCount >= 1
			CompletePractice3()
		EndIf
	ElseIf st == 50 && iContractType == 3 && iContractProg < 15
		iContractProg += 1
		Debug.Notification("Encargo Taller (La Logia): " + iContractProg + " / 15")
		If iContractProg >= 15
			CompleteRotatingContract()
		EndIf
	EndIf
EndEvent

Event Actor.OnPlayerCraftItem(Actor akSender, ObjectReference akBench, Location akLocation, Form akCreatedItem)
	Int st = GetStage()
	If st == 30
		If iSuitChemCount < 1
			iSuitChemCount += 1
			Debug.Notification("Talleres (Traje/Farmacia): 1 / 1")
			SetObjectiveCompleted(31, True)
			SetObjectiveDisplayed(31, False)
			EnsureMarkersFilled()
		ElseIf iWeaponModCount < 2
			iWeaponModCount += 1
			Debug.Notification("Talleres (Armas/Equipo): " + iWeaponModCount + " / 2")
			If iWeaponModCount >= 2
				SetObjectiveCompleted(30, True)
				SetObjectiveDisplayed(30, False)
				EnsureMarkersFilled()
			EndIf
		EndIf
		If iWeaponModCount >= 2 && iSuitChemCount >= 1
			CompletePractice3()
		EndIf
	ElseIf st == 40 && iBatchCraftCount < 20 && akCreatedItem != ResAdaptiveFrame && akCreatedItem != ResZeroWire
		iBatchCraftCount += 1
		Debug.Notification("Lote industrial (Marcos dinamicos): " + iBatchCraftCount + " / 20")
		If iBatchCraftCount >= 20
			CompletePractice4()
		EndIf
	ElseIf st == 50 && iContractType == 3 && iContractProg < 15 && akCreatedItem != ResAdaptiveFrame && akCreatedItem != ResZeroWire
		iContractProg += 1
		Debug.Notification("Encargo Taller (La Logia): " + iContractProg + " / 15")
		If iContractProg >= 15
			CompleteRotatingContract()
		EndIf
	EndIf
EndEvent

Function ShowCurrentProgress()
	Int st = GetStage()
	Int btn = 1
	If st <= 10
		Message m1 = Game.GetFormFromFile(0x00000C02, "ElSecretoDeVasco.esm") as Message
		If m1
			Int sc = iScanCount
			If sc > 6
				sc = 6
			EndIf
			Int mn = iMineCount
			If mn > 10
				mn = 10
			EndIf
			btn = m1.Show(sc as Float, mn as Float)
		EndIf
	ElseIf st == 20
		Message m2 = Game.GetFormFromFile(0x00000C03, "ElSecretoDeVasco.esm") as Message
		If m2
			Int sl = iSolScans
			If sl > 3
				sl = 3
			EndIf
			Int nr = iNarionScans
			If nr > 2
				nr = 2
			EndIf
			btn = m2.Show(sl as Float, nr as Float)
		EndIf
	ElseIf st == 30
		Message m3 = Game.GetFormFromFile(0x00000C04, "ElSecretoDeVasco.esm") as Message
		If m3
			Int wm = iWeaponModCount
			If wm > 2
				wm = 2
			EndIf
			Int sc3 = iSuitChemCount
			If sc3 > 1
				sc3 = 1
			EndIf
			btn = m3.Show(wm as Float, sc3 as Float)
		EndIf
	ElseIf st == 40
		Message m4 = Game.GetFormFromFile(0x00000C05, "ElSecretoDeVasco.esm") as Message
		If m4
			Int bc = iBatchCraftCount
			If bc > 20
				bc = 20
			EndIf
			btn = m4.Show(bc as Float)
		EndIf
	Else
		Message m5 = Game.GetFormFromFile(0x00000C06, "ElSecretoDeVasco.esm") as Message
		If m5
			Int tgt = 3
			If iContractType == 2
				tgt = 10
			ElseIf iContractType == 3
				tgt = 15
			EndIf
			btn = m5.Show(iContractsCompleted as Float, iContractProg as Float, tgt as Float)
		EndIf
	EndIf
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Function ShowScienceSkillStatus()
	ResolveForms()
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf
	Int t1 = 0
	If PerkSurveying && p.HasPerk(PerkSurveying)
		t1 += 1
	EndIf
	If PerkGeology && p.HasPerk(PerkGeology)
		t1 += 1
	EndIf
	If PerkResearchMethods && p.HasPerk(PerkResearchMethods)
		t1 += 1
	EndIf
	If PerkAstrodynamics && p.HasPerk(PerkAstrodynamics)
		t1 += 1
	EndIf
	If PerkMedicine && p.HasPerk(PerkMedicine)
		t1 += 1
	EndIf

	Int t2 = 0
	If PerkScanning && p.HasPerk(PerkScanning)
		t2 += 1
	EndIf
	If PerkWeaponEng && p.HasPerk(PerkWeaponEng)
		t2 += 1
	EndIf
	If PerkSpacesuitDesign && p.HasPerk(PerkSpacesuitDesign)
		t2 += 1
	EndIf
	If PerkBotany && p.HasPerk(PerkBotany)
		t2 += 1
	EndIf
	If PerkZoology && p.HasPerk(PerkZoology)
		t2 += 1
	EndIf

	Int hasOE = 0
	If HasOutpostEngineering()
		hasOE = 1
	EndIf

	Message mSkills = Game.GetFormFromFile(0x00000C07, "ElSecretoDeVasco.esm") as Message
	If mSkills
		Int sbtn = mSkills.Show(p.GetLevel() as Float, t1 as Float, t2 as Float, hasOE as Float)
		If sbtn == 0
			bCloseTransceiverNow = True
		EndIf
	EndIf
EndFunction

Function ReplayAcademyVoice()
	If bReplayBusy
		Return
	EndIf
	bReplayBusy = True
	BringVascoClose(6.0)
	Int st = GetStage()
	If st <= 10
		SpeakAcademyTopic(0x00000C32)
	ElseIf st == 20
		SpeakAcademyTopic(0x00000C33)
	ElseIf st == 30
		If bP3WaitingMats
			SpeakAcademyTopic(0x00000C38)
		Else
			SpeakAcademyTopic(0x00000C39)
		EndIf
	ElseIf st == 40
		SpeakAcademyTopic(0x00000C35)
	ElseIf st == 50
		If iContractsCompleted == 0 && iContractProg == 0
			SpeakAcademyTopic(0x00000C36)
		Else
			SpeakAcademyTopic(0x00000C37)
		EndIf
	Else
		SpeakAcademyTopic(0x00000A6F)
	EndIf
	bReplayBusy = False
EndFunction

Function OpenAcademyTransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	bMenuBusy = True
	bCloseTransceiverNow = False
	Message menuMsg = Game.GetFormFromFile(0x00000C01, "ElSecretoDeVasco.esm") as Message
	If !menuMsg
		bMenuBusy = False
		Return
	EndIf

	Bool bLoop = True
	While bLoop
		Int btn = menuMsg.Show()
		If btn == 0
			ShowCurrentProgress()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 1
			bLoop = False
			bMenuBusy = False
			ReplayAcademyVoice()
			Return
		ElseIf btn == 2
			ShowScienceSkillStatus()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 3
			ElSecretoDeVasco_Act2Controller act2 = Act2Quest as ElSecretoDeVasco_Act2Controller
			If act2
				If act2.OpenMaterialLookupSubmenu()
					bLoop = False
					bMenuBusy = False
					act2.PlayPendingMaterialVoice()
					Return
				ElseIf act2.ShouldCloseTransceiver()
					bLoop = False
				EndIf
			EndIf
		ElseIf btn == 4
			bLoop = False
			BringVascoClose(4.0)
			Message mCalled = Game.GetFormFromFile(0x00000846, "ElSecretoDeVasco.esm") as Message
			If mCalled
				mCalled.Show()
			EndIf
		Else
			bLoop = False
		EndIf
	EndWhile

	bMenuBusy = False
EndFunction
