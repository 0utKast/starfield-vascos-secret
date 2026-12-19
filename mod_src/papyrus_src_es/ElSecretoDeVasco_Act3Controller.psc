Scriptname ElSecretoDeVasco_Act3Controller extends Quest
{Controlador Acto III de El secreto de Vasco (Capa 03: Red Interestelar - Andraphon He-3 -> Enlace intersistema con Alfa Centauri -> Puesto de tripulacion -> Defensa de puestos 1 + Torretas/MiniBot -> Incursion Flota Carmesi -> Epilogo).}

Int Property ModVersion = 1020 AutoReadOnly
Int CurrentVersion = 0

Group Act2AndAliases
	Quest Property Act2Quest Auto Mandatory
	Quest Property SupplyQuest Auto Mandatory
	Quest Property ResearchQuest Auto Mandatory
	ReferenceAlias Property Alias_Vasco Auto Mandatory
	ReferenceAlias Property Alias_VascoFollow Auto Mandatory
	ReferenceAlias Property Alias_PlayerShip Auto Mandatory
	ReferenceAlias Property Alias_AndraphonOutpost Auto Mandatory
	ReferenceAlias Property Alias_PartnerOutpost Auto Mandatory
	ReferenceAlias Property Alias_NarionMarker Auto Mandatory
	ReferenceAlias Property Alias_ViewportArea Auto Mandatory
	ReferenceAlias Property Alias_Raider1 Auto Mandatory
	ReferenceAlias Property Alias_Raider2 Auto Mandatory
	ReferenceAlias Property Alias_Raider3 Auto Mandatory
EndGroup

Group VanillaSystems
	Quest Property SQCompanions Auto Mandatory
	Quest Property SQCrew Auto Mandatory
	Quest Property SQOutpostCargoLink Auto Mandatory
	Quest Property PlayerSkillsQuest Auto Mandatory
	ActorValue Property AVLockedIn Auto Mandatory
	ActorValue Property AVCarryWeight Auto Mandatory
	ActorValue Property AVHarvesterRateMult Auto Mandatory
	MiscObject Property ItemCredits Auto Mandatory
	Book Property FinalArchiveNote Auto Mandatory
EndGroup

Group Locations
	Location Property LocNarion Auto Mandatory
	Location Property LocAndraphon Auto Mandatory
	Location Property LocAndraphonSurface Auto Mandatory
	Location Property LocAndraphonOrbit Auto Mandatory
	Location Property LocZamka Auto Mandatory
EndGroup

Group CoreMessagesAndTopics
	Message Property MsgAct3OfferMenu Auto Mandatory
	Message Property MsgAct3TransceiverMenu Auto Mandatory
	Message Property MsgAct3RecipeMenu Auto Mandatory
	Message Property MsgAct3Complete Auto Mandatory
	Message Property MsgAct3SupplyCheck Auto Mandatory
	Message Property MsgVascoCalled Auto Mandatory
	Topic Property TopVascoBloqueoOtro Auto Mandatory
EndGroup

; Estados y flags persistentes en partida guardada
Bool bMenuBusy = False
Bool bCloseTransceiverNow = False
Bool bIntroBusy = False
Bool bAdvancingStage = False
Bool bReplayBusy = False
Bool bAct3RewardGranted = False
Bool bLegacyCarryWeightMigrated = False
Bool bAnnouncedAndraphonOrbit = False
Bool bNotifiedNarionSystem = False
Bool bInWorkshopMode = False

Bool bHasHe3Extractor = False
Bool bHasPower = False
Bool bHasGasStorage = False
Bool bLinkedHe3ToGas = False
Bool bHasInterCargoLink = False
Bool bLinkedFuelHe3 = False
Bool bHasCrewStation = False
Bool bShownCrewSubObjective = False
Bool bRaidSpawned = False
Bool bPowerAlertActive = False

Bool bWaitingSupply = False
Bool bPendingSupplyPopup = False
Bool bSupplyNotifiedThisLoad = False
Bool bAnnouncedRadioSupplyOnce = False
Bool bWaitingSkillRank2 = False
Bool bWaitingResearch = False
Bool bWaitingResearchSupply = False
Bool bEvaluatingSupply = False
Bool bSpeechBusy = False
Topic LastSpokenTopic = None
Float LastSpokenTime = 0.0
Bool bAnnouncedDefenseResearch = False
Quest CrewSubQuest = None
Quest ShipSubQuest = None
Quest Rank2SubQuest = None
Bool bWaitingShipPrep = False
Bool bWaitingCrewRecruit = False
Bool bCrewHiredPhase = False
Bool bCrewSubRewarded = False
Int PausedSupplyStage = 0
Int PendingPostWorkshopBriefStage = 0
Topic PendingMatVoiceTopic = None
SpaceshipReference LastRegisteredShip = None

Int TimerSupplyPoll = 70
Int TimerShortageCheck = 71
Int TimerResearchPoll = 72
Int TimerCrewPoll = 73
Int TimerCargoLinkPoll = 74
Int TimerRaidPoll = 75
Int TimerLocationPoll = 76
Int TimerVascoVoiceEscort = 77

; Formas de runtime (Starfield.esm + ElSecretoDeVasco.esm)
Form ResIron = None
Form ResAluminum = None
Form ResNickel = None
Form ResCopper = None
Form ResLead = None
Form ResBeryllium = None
Form ResTungsten = None
Form ResTitanium = None
Form ResFluorine = None
Form ResChlorine = None
Form ResAdaptiveFrame = None
Form ResZeroWire = None
Form ResCommRelay = None
Form ResReactiveGauge = None
Form ResPositronBattery = None
Form ResHelium3 = None

Form FormOutpostBeacon = None
Form FormHe3Harvester = None
Form FormHe3AtmHarvester = None
Form FormGasStorageSm = None
Form FormGasStorageMed = None
Form FormGasStorageLarge = None
Form FormInterCargoLinkMarker = None
Form FormInterCargoLinkIn = None
Form FormInterCargoLinkOut = None
Form FormTurretBallistic = None
Form FormTurretLaser = None
Form FormTurretLaserCompact = None
Form FormTurretBallistic2 = None
Form FormTurretLaser2 = None
Form FormMiniBotSecurity = None

Form FormStorageSolidSm = None
Form FormStorageSolidMed = None
Form FormStorageSolidLarge = None
Form FormWarehouseSm = None
Form FormWarehouseMed = None
Form FormWarehouseLarge = None

ActorBase FormRadioVendorBase = None
Form FormRadioVendorCont = None
Keyword KwVendorContainer01 = None
Form FormShipRepairKit = None
Faction FormRadioVendorFactKiosk = None
Faction FormRadioVendorFactTrade = None

Float LastVendorRestockDay = -99.0
Int VendorDailyCreditsLeft = 11000
Int[] VendorDailyStock
Form[] RadioTacticalForms

Keyword KwdHarvesters = None
Keyword KwdPower = None
Keyword KwdOutpostPowerObj = None
Keyword KwdCargoLinkFueled = None
Keyword KwdCrewStation = None
Keyword KwdCrewMgmt = None
Keyword KwdTurret = None
Keyword KwdSecurityBot = None
Keyword KwdOutpostRobot = None

ActorValue AVPowerGenerated = None
ActorValue AVPowerRequired = None
ActorValue AVSpaceshipCrewSlots = None
ActorValue AVAggression = None

ResearchProject ProjOutpostDefense1 = None
ConditionForm CondOutpostEngRank2 = None
ObjectReference LodgeResearchRef = None
ObjectReference NyssaViewportRef = None

ActorBase RaiderBaseTier1 = None
ActorBase RaiderBaseTier2 = None
ActorBase RaiderBaseTier3 = None
ActorBase RaiderBaseTier4 = None
ActorBase RaiderBaseTier5 = None
ActorBase RaiderBaseTier6 = None

Event OnInit()
	CurrentVersion = ModVersion
	RegisterEvents()
	If GetStage() >= 120 && !IsCompleted()
		CompleteQuest()
	EndIf
	SyncAct3State()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	Int prevVer = CurrentVersion
	CurrentVersion = ModVersion
	bInWorkshopMode = False
	bMenuBusy = False
	bAdvancingStage = False
	bEvaluatingSupply = False
	bPowerAlertActive = False
	bNotifiedNarionSystem = False
	bPendingSupplyPopup = False
	bSupplyNotifiedThisLoad = False
	bSpeechBusy = False
	LastSpokenTopic = None
	LastSpokenTime = 0.0
	Actor vSafe = GetVascoActor()
	If vSafe
		vSafe.SetRestrained(False)
		vSafe.ClearLookAt()
		vSafe.EvaluatePackage(True)
	EndIf
	RegisterEvents()
	If GetStage() >= 120 && !IsCompleted()
		CompleteQuest()
	EndIf
	If bAct3RewardGranted && !bLegacyCarryWeightMigrated
		GrantOrMigrateAct3CarryBonus(True)
	EndIf
	If prevVer < 1010 && IsTacticalSupplyRewardUnlocked()
		RefreshDailyVendorCycleIfNeeded()
		Debug.Notification("Suministro táctico desbloqueado en el Transceptor: munición y curación disponibles.")
	EndIf
	If prevVer < 1000 && GetStage() == 20 && !bWaitingShipPrep && !IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
		ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
		If shipCtrl && !shipCtrl.IsShipSubbranchActive() && !shipCtrl.IsShipSubbranchDone()
			bWaitingShipPrep = True
			SetObjectiveDisplayed(20, False)
			Self.SetActive(False)
			shipCtrl.StartShipSubbranch()
			SyncVascoFollowAlias()
			Return
		EndIf
	EndIf
	SyncAct3State()
EndEvent

Function ResolveRuntimeForms()
	If !ResIron
		ResIron = Game.GetFormFromFile(0x0000556E, "Starfield.esm")
	EndIf
	If !ResAluminum
		ResAluminum = Game.GetFormFromFile(0x0000557D, "Starfield.esm")
	EndIf
	If !ResNickel
		ResNickel = Game.GetFormFromFile(0x00005572, "Starfield.esm")
	EndIf
	If !ResCopper
		ResCopper = Game.GetFormFromFile(0x00005576, "Starfield.esm")
	EndIf
	If !ResLead
		ResLead = Game.GetFormFromFile(0x00005568, "Starfield.esm")
	EndIf
	If !ResBeryllium
		ResBeryllium = Game.GetFormFromFile(0x000057D9, "Starfield.esm")
	EndIf
	If !ResTungsten
		ResTungsten = Game.GetFormFromFile(0x0000556B, "Starfield.esm")
	EndIf
	If !ResTitanium
		ResTitanium = Game.GetFormFromFile(0x0000556D, "Starfield.esm")
	EndIf
	If !ResFluorine
		ResFluorine = Game.GetFormFromFile(0x00005577, "Starfield.esm")
	EndIf
	If !ResChlorine
		ResChlorine = Game.GetFormFromFile(0x0000557C, "Starfield.esm")
	EndIf
	If !ResAdaptiveFrame
		ResAdaptiveFrame = Game.GetFormFromFile(0x00246B6A, "Starfield.esm")
	EndIf
	If !ResZeroWire
		ResZeroWire = Game.GetFormFromFile(0x00246B65, "Starfield.esm")
	EndIf
	If !ResCommRelay
		ResCommRelay = Game.GetFormFromFile(0x00246B64, "Starfield.esm")
	EndIf
	If !ResReactiveGauge
		ResReactiveGauge = Game.GetFormFromFile(0x00246B6F, "Starfield.esm")
	EndIf
	If !ResPositronBattery
		ResPositronBattery = Game.GetFormFromFile(0x00246B71, "Starfield.esm")
	EndIf
	If !ResHelium3
		ResHelium3 = Game.GetFormFromFile(0x0000558E, "Starfield.esm")
	EndIf

	If !FormOutpostBeacon
		FormOutpostBeacon = Game.GetFormFromFile(0x002C60E9, "Starfield.esm")
	EndIf
	If !FormHe3Harvester
		FormHe3Harvester = Game.GetFormFromFile(0x0006AC84, "Starfield.esm")
	EndIf
	If !FormHe3AtmHarvester
		FormHe3AtmHarvester = Game.GetFormFromFile(0x000083FE, "Starfield.esm")
	EndIf
	If !FormGasStorageSm
		FormGasStorageSm = Game.GetFormFromFile(0x00273199, "Starfield.esm")
	EndIf
	If !FormGasStorageMed
		FormGasStorageMed = Game.GetFormFromFile(0x0018585E, "Starfield.esm")
	EndIf
	If !FormGasStorageLarge
		FormGasStorageLarge = Game.GetFormFromFile(0x0018585D, "Starfield.esm")
	EndIf
	If !FormInterCargoLinkMarker
		FormInterCargoLinkMarker = Game.GetFormFromFile(0x00219523, "Starfield.esm")
	EndIf
	If !FormInterCargoLinkIn
		FormInterCargoLinkIn = Game.GetFormFromFile(0x00100B62, "Starfield.esm")
	EndIf
	If !FormInterCargoLinkOut
		FormInterCargoLinkOut = Game.GetFormFromFile(0x00100B63, "Starfield.esm")
	EndIf
	If !FormTurretBallistic
		FormTurretBallistic = Game.GetFormFromFile(0x002E181C, "Starfield.esm")
	EndIf
	If !FormTurretLaser
		FormTurretLaser = Game.GetFormFromFile(0x001E6640, "Starfield.esm")
	EndIf
	If !FormTurretLaserCompact
		FormTurretLaserCompact = Game.GetFormFromFile(0x00113D5C, "Starfield.esm")
	EndIf
	If !FormTurretBallistic2
		FormTurretBallistic2 = Game.GetFormFromFile(0x001099A4, "Starfield.esm")
	EndIf
	If !FormTurretLaser2
		FormTurretLaser2 = Game.GetFormFromFile(0x001E663E, "Starfield.esm")
	EndIf
	If !FormMiniBotSecurity
		FormMiniBotSecurity = Game.GetFormFromFile(0x0004297D, "Starfield.esm")
	EndIf
	If !FormStorageSolidSm
		FormStorageSolidSm = Game.GetFormFromFile(0x0023AED9, "Starfield.esm")
	EndIf
	If !FormStorageSolidMed
		FormStorageSolidMed = Game.GetFormFromFile(0x0023AEDA, "Starfield.esm")
	EndIf
	If !FormStorageSolidLarge
		FormStorageSolidLarge = Game.GetFormFromFile(0x0023AEDB, "Starfield.esm")
	EndIf
	If !FormWarehouseSm
		FormWarehouseSm = Game.GetFormFromFile(0x0029B453, "Starfield.esm")
	EndIf
	If !FormWarehouseMed
		FormWarehouseMed = Game.GetFormFromFile(0x001E741E, "Starfield.esm")
	EndIf
	If !FormWarehouseLarge
		FormWarehouseLarge = Game.GetFormFromFile(0x001E741D, "Starfield.esm")
	EndIf

	If !KwdHarvesters
		KwdHarvesters = Game.GetFormFromFile(0x00008406, "Starfield.esm") as Keyword
	EndIf
	If !KwdPower
		KwdPower = Game.GetFormFromFile(0x0005A6DE, "Starfield.esm") as Keyword
	EndIf
	If !KwdOutpostPowerObj
		KwdOutpostPowerObj = Game.GetFormFromFile(0x001CCE2E, "Starfield.esm") as Keyword
	EndIf
	If !KwdCargoLinkFueled
		KwdCargoLinkFueled = Game.GetFormFromFile(0x00216F84, "Starfield.esm") as Keyword
	EndIf
	If !KwdCrewStation
		KwdCrewStation = Game.GetFormFromFile(0x000AE635, "Starfield.esm") as Keyword
	EndIf
	If !KwdCrewMgmt
		KwdCrewMgmt = Game.GetFormFromFile(0x00100A2C, "Starfield.esm") as Keyword
	EndIf
	If !KwdTurret
		KwdTurret = Game.GetFormFromFile(0x001CCE2A, "Starfield.esm") as Keyword
	EndIf
	; Sobrescribir incondicionalmente para reparar saves previos (antes apuntaba a 0x001CCE2B)
	KwdSecurityBot = Game.GetFormFromFile(0x002253D3, "Starfield.esm") as Keyword
	If !KwdOutpostRobot
		KwdOutpostRobot = Game.GetFormFromFile(0x00100A2D, "Starfield.esm") as Keyword
	EndIf

	If !AVPowerGenerated
		AVPowerGenerated = Game.GetFormFromFile(0x0000032E, "Starfield.esm") as ActorValue
	EndIf
	If !AVPowerRequired
		AVPowerRequired = Game.GetFormFromFile(0x00000330, "Starfield.esm") as ActorValue
	EndIf
	If !AVSpaceshipCrewSlots
		AVSpaceshipCrewSlots = Game.GetFormFromFile(0x002CC9EA, "Starfield.esm") as ActorValue
	EndIf
	If !AVAggression
		AVAggression = Game.GetAggressionAV()
	EndIf

	If !ProjOutpostDefense1
		ProjOutpostDefense1 = Game.GetFormFromFile(0x00389F0D, "Starfield.esm") as ResearchProject
	EndIf
	If !CondOutpostEngRank2
		CondOutpostEngRank2 = Game.GetFormFromFile(0x00000F80, "ElSecretoDeVasco.esm") as ConditionForm
	EndIf
	If !CrewSubQuest
		CrewSubQuest = Game.GetFormFromFile(0x00000826, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !ShipSubQuest
		ShipSubQuest = Game.GetFormFromFile(0x00000827, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !Rank2SubQuest
		Rank2SubQuest = Game.GetFormFromFile(0x00000828, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !LodgeResearchRef
		LodgeResearchRef = Game.GetFormFromFile(0x00004A30, "Starfield.esm") as ObjectReference
	EndIf
	If !NyssaViewportRef
		NyssaViewportRef = Game.GetFormFromFile(0x0001E44C, "Starfield.esm") as ObjectReference
	EndIf

	If !RaiderBaseTier1
		RaiderBaseTier1 = Game.GetFormFromFile(0x00010B2E, "Starfield.esm") as ActorBase
	EndIf
	If !RaiderBaseTier2
		RaiderBaseTier2 = Game.GetFormFromFile(0x00010B38, "Starfield.esm") as ActorBase
	EndIf
	If !RaiderBaseTier3
		RaiderBaseTier3 = Game.GetFormFromFile(0x00009CED, "Starfield.esm") as ActorBase
	EndIf
	If !RaiderBaseTier4
		RaiderBaseTier4 = Game.GetFormFromFile(0x00009CEF, "Starfield.esm") as ActorBase
	EndIf
	If !RaiderBaseTier5
		RaiderBaseTier5 = Game.GetFormFromFile(0x00009CEE, "Starfield.esm") as ActorBase
	EndIf
	If !RaiderBaseTier6
		RaiderBaseTier6 = Game.GetFormFromFile(0x0012D034, "Starfield.esm") as ActorBase
	EndIf
	If !FormRadioVendorBase
		FormRadioVendorBase = Game.GetFormFromFile(0x001150B2, "Starfield.esm") as ActorBase
	EndIf
	If !FormRadioVendorCont
		FormRadioVendorCont = Game.GetFormFromFile(0x001150B4, "Starfield.esm")
	EndIf
	If !KwVendorContainer01
		KwVendorContainer01 = Game.GetFormFromFile(0x0010FCD1, "Starfield.esm") as Keyword
	EndIf
	If !FormShipRepairKit
		FormShipRepairKit = Game.GetFormFromFile(0x0003FB19, "Starfield.esm")
	EndIf
	If !FormRadioVendorFactKiosk
		FormRadioVendorFactKiosk = Game.GetFormFromFile(0x001150B5, "Starfield.esm") as Faction
	EndIf
	If !FormRadioVendorFactTrade
		FormRadioVendorFactTrade = Game.GetFormFromFile(0x0019AC45, "Starfield.esm") as Faction
	EndIf
EndFunction

Function RegisterEvents()
	Actor p = Game.GetPlayer()
	If p
		RegisterForRemoteEvent(p, "OnPlayerLoadGame")
		RegisterForRemoteEvent(p, "OnLocationChange")
		RegisterForRemoteEvent(p, "OnExitShipInterior")
		RegisterForRemoteEvent(p, "OnHomeShipSet")
		RegisterForRemoteEvent(p, "OnOutpostPlaced")
		RegisterForRemoteEvent(p, "OnPlayerCompleteResearch")
		RegisterForRemoteEvent(p, "OnItemAdded")
		RegisterForRemoteEvent(p, "OnItemRemoved")
	EndIf
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship
		Alias_PlayerShip.ForceRefTo(ship)
		If LastRegisteredShip != ship
			If LastRegisteredShip
				UnregisterForRemoteEvent(LastRegisteredShip, "OnLocationChange")
				UnregisterForRemoteEvent(LastRegisteredShip, "OnShipScan")
				UnregisterForRemoteEvent(LastRegisteredShip, "OnShipLanding")
			EndIf
			RegisterForRemoteEvent(ship, "OnLocationChange")
			RegisterForRemoteEvent(ship, "OnShipScan")
			RegisterForRemoteEvent(ship, "OnShipLanding")
			LastRegisteredShip = ship
		EndIf
	EndIf
	SQ_OutpostCargoLinkScript linkSys = SQOutpostCargoLink as SQ_OutpostCargoLinkScript
	If linkSys
		RegisterForCustomEvent(linkSys, "SQ_OutpostCargoLinkChanged")
	EndIf
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopMode")
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopObjectPlaced")
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopObjectRemoved")
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopOutputLink")
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnOutpostItemPowerOff")
	RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnOutpostItemPowerOn")
	RegisterForRemoteEvent(Alias_PartnerOutpost, "OnWorkshopMode")
	RegisterForRemoteEvent(Alias_PartnerOutpost, "OnWorkshopObjectPlaced")
	RegisterForRemoteEvent(Alias_PartnerOutpost, "OnWorkshopObjectRemoved")
	RegisterForRemoteEvent(Alias_Raider1, "OnDeath")
	RegisterForRemoteEvent(Alias_Raider2, "OnDeath")
	RegisterForRemoteEvent(Alias_Raider3, "OnDeath")
EndFunction

Actor Function GetVascoActor()
	Actor v = Alias_Vasco.GetActorReference()
	If !v
		ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
		If mainCtrl
			v = mainCtrl.GetVascoActor()
		EndIf
	EndIf
	If !v
		ActorBase vb = Game.GetFormFromFile(0x000057BB, "Starfield.esm") as ActorBase
		If vb
			v = vb.GetUniqueActor()
		EndIf
	EndIf
	If v && Alias_Vasco.GetActorReference() != v
		Alias_Vasco.ForceRefTo(v)
	EndIf
	Return v
EndFunction

Topic Function GetAct3Topic(Int aiFormId)
	Return Game.GetFormFromFile(aiFormId, "ElSecretoDeVasco.esm") as Topic
EndFunction

Message Function GetAct3Message(Int aiFormId)
	Return Game.GetFormFromFile(aiFormId, "ElSecretoDeVasco.esm") as Message
EndFunction

Function SpeakLine(Actor akSpeaker, Topic akTopic, Bool abWait = False)
	If !akSpeaker || !akTopic
		Return
	EndIf
	Float nowReal = Utility.GetCurrentRealTime()
	If akTopic == LastSpokenTopic && (nowReal - LastSpokenTime) >= 0.0 && (nowReal - LastSpokenTime) < 8.0
		Return
	EndIf
	Int lw = 0
	While bSpeechBusy && lw < 120
		Utility.Wait(0.25)
		lw += 1
	EndWhile
	bSpeechBusy = True
	Actor p = Game.GetPlayer()
	Bool isVasco = (akSpeaker == GetVascoActor())
	If isVasco
		If p && !IsPlayerInSpaceNow() && !p.IsInInterior() && !bInWorkshopMode
			Float dMove = akSpeaker.GetDistance(p)
			If !akSpeaker.Is3DLoaded() || akSpeaker.GetParentCell() != p.GetParentCell() || dMove > 25.0 || dMove < 0.0
				akSpeaker.SetRestrained(False)
				akSpeaker.MoveTo(p, 2.5, 2.5, 0.0, False)
				akSpeaker.SetLookAt(p)
				akSpeaker.EvaluatePackage()
				Utility.Wait(0.30)
				dMove = akSpeaker.GetDistance(p)
			EndIf
			If dMove >= 0.0 && dMove <= 8.0 && !akSpeaker.IsInCombat()
				akSpeaker.SetRestrained(True)
				akSpeaker.SetLookAt(p)
			Else
				akSpeaker.SetRestrained(False)
				akSpeaker.SetLookAt(p)
				akSpeaker.EvaluatePackage()
			EndIf
		Else
			akSpeaker.SetRestrained(False)
		EndIf
	EndIf
	Int w = 0
	While (akSpeaker.IsTalking() || (p && p.IsTalking())) && w < 96
		Utility.Wait(0.25)
		w += 1
	EndWhile
	If w > 0
		Utility.Wait(0.25)
	EndIf
	LastSpokenTopic = akTopic
	LastSpokenTime = Utility.GetCurrentRealTime()
	akSpeaker.Say(akTopic, None, True)
	If isVasco
		If !IsPlayerInSpaceNow() && akSpeaker.Is3DLoaded() && p && !p.IsInInterior()
			StartTimer(0.6, TimerVascoVoiceEscort)
		EndIf
	EndIf
	Utility.Wait(0.45)
	bSpeechBusy = False
	If abWait
		Utility.Wait(0.2)
	EndIf
EndFunction

Function BringVascoCloseToPlayer(Float afDist = 6.0)
	Actor vasco = GetVascoActor()
	Actor p = Game.GetPlayer()
	If !vasco || !p || IsPlayerInSpaceNow() || p.IsInInterior()
		Return
	EndIf
	Float d = vasco.GetDistance(p)
	If !vasco.Is3DLoaded() || vasco.GetParentCell() != p.GetParentCell() || d > afDist || d < 0.0
		vasco.MoveTo(p, 2.2, 2.2, 0.0, False)
	EndIf
	vasco.EvaluatePackage()
EndFunction

ElSecretoDeVasco_QuestController Function GetMainController()
	Return Game.GetFormFromFile(0x00000820, "ElSecretoDeVasco.esm") as ElSecretoDeVasco_QuestController
EndFunction

Bool Function IsAct3IntroBusy()
	Return bIntroBusy
EndFunction

Function SyncVascoFollowAlias()
	ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
	If mainCtrl
		mainCtrl.SyncAllVascoIsolation()
	EndIf
EndFunction

Bool Function HasOtherLockedCompanionConflict()
	SQ_CompanionsScript sqc = SQCompanions as SQ_CompanionsScript
	If !sqc
		Return False
	EndIf
	Actor activeComp = sqc.GetActiveActor()
	If activeComp && activeComp != GetVascoActor() && activeComp.GetValue(AVLockedIn) >= 1.0
		Return True
	EndIf
	Return False
EndFunction

Function HandleVascoPostAct2Interact()
	If bIntroBusy || bMenuBusy
		Return
	EndIf
	Int st = GetStage()
	If st >= 20 || !Act2Quest || Act2Quest.GetStage() < 120
		Return
	EndIf
	If HasOtherLockedCompanionConflict()
		Message mLock = GetAct3Message(0x00000D23)
		SpeakLine(GetVascoActor(), TopVascoBloqueoOtro, True)
		If mLock
			mLock.Show()
		EndIf
		Return
	EndIf
	Int btn = MsgAct3OfferMenu.Show()
	If btn == 0
		StartAct3WithVasco()
	ElseIf btn == 1
		ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
		Actor vasco = GetVascoActor()
		If mainCtrl && vasco
			mainCtrl.RunExplicitVanillaDialogue(vasco)
		EndIf
	EndIf
EndFunction

Function StartAct3WithVasco()
	If bIntroBusy || GetStage() >= 20
		Return
	EndIf
	If !Act2Quest || Act2Quest.GetStage() < 120
		Return
	EndIf
	If HasOtherLockedCompanionConflict()
		Message mLock = GetAct3Message(0x00000D23)
		SpeakLine(GetVascoActor(), TopVascoBloqueoOtro, True)
		If mLock
			mLock.Show()
		EndIf
		Return
	EndIf
	bIntroBusy = True
	ResolveRuntimeForms()
	Actor vasco = GetVascoActor()
	Actor p = Game.GetPlayer()

	ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
	If vasco
		If mainCtrl
			mainCtrl.ApplyVascoMissionSilence(True, True, True)
		Else
			vasco.SetValue(AVLockedIn, 1.0)
		EndIf
		Alias_VascoFollow.ForceRefTo(vasco)
		vasco.EvaluatePackage(True)
		Int wt = 0
		While vasco.IsTalking() && wt < 12
			Utility.Wait(0.25)
			wt += 1
		EndWhile
	EndIf
	GlobalVariable globLock = Game.GetFormFromFile(0x002C5A92, "Starfield.esm") as GlobalVariable
	If globLock
		globLock.SetValue(1.0)
	EndIf

	BringVascoCloseToPlayer(4.0)
	Utility.Wait(0.3)
	SpeakLine(vasco, GetAct3Topic(0x00000E00), True)
	Utility.Wait(21.2)
	If p
		Topic tAccept = GetAct3Topic(0x00000E01)
		If tAccept
			p.Say(tAccept, None, True)
			Utility.Wait(5.7)
		EndIf
	EndIf

	SyncPartnerOutpostFromAct2()
	SetStage(20)
	SyncVascoFollowAlias()
	ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
	If shipCtrl && !shipCtrl.IsShipSubbranchDone()
		bWaitingShipPrep = True
		SetObjectiveDisplayed(20, False)
		Self.SetActive(False)
		shipCtrl.StartShipSubbranch()
	Else
		SetObjectiveDisplayed(20, True, True)
		Self.SetActive(True)
		CheckLocationProgression()
	EndIf
	bIntroBusy = False
EndFunction

ElSecretoDeVasco_ShipController Function GetShipController()
	ResolveRuntimeForms()
	Return ShipSubQuest as ElSecretoDeVasco_ShipController
EndFunction

ElSecretoDeVasco_Rank2Controller Function GetRank2Controller()
	ResolveRuntimeForms()
	Return Rank2SubQuest as ElSecretoDeVasco_Rank2Controller
EndFunction

Function OnRank2SubbranchCompleted()
	bWaitingSkillRank2 = False
	If GetStage() == 90
		EvaluateDefenseResearchGate(True)
	EndIf
EndFunction

Function OnShipSubbranchCompleted()
	bWaitingShipPrep = False
	bNotifiedNarionSystem = False
	RegisterEvents()
	If GetStage() >= 120 && !IsCompleted()
		CompleteQuest()
	EndIf
	SyncVascoFollowAlias()
	If GetStage() == 20
		SetObjectiveDisplayed(20, True, True)
		Self.SetActive(True)
		StartTimer(3.5, TimerLocationPoll)
	EndIf
EndFunction

Function SyncPartnerOutpostFromAct2()
	If Alias_PartnerOutpost.GetRef()
		Return
	EndIf
	ElSecretoDeVasco_Act2Controller a2 = Act2Quest as ElSecretoDeVasco_Act2Controller
	If a2 && a2.Alias_ZamkaOutpost && a2.Alias_ZamkaOutpost.GetRef()
		Alias_PartnerOutpost.ForceRefTo(a2.Alias_ZamkaOutpost.GetRef())
	ElseIf a2 && a2.Alias_KurtzOutpost && a2.Alias_KurtzOutpost.GetRef()
		Alias_PartnerOutpost.ForceRefTo(a2.Alias_KurtzOutpost.GetRef())
	EndIf
EndFunction

Function SyncAct3State()
	ResolveRuntimeForms()
	RepairCrewBarAliases()
	SyncPartnerOutpostFromAct2()
	If Alias_NarionMarker && Alias_NarionMarker.GetRef()
		Alias_NarionMarker.Clear()
	EndIf
	Int st = GetStage()
	If st < 20 || st >= 120
		SyncVascoFollowAlias()
		Return
	EndIf
	If st == 20 && bWaitingShipPrep
		ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
		If shipCtrl && !shipCtrl.IsShipSubbranchDone()
			SetObjectiveDisplayed(20, False)
			Self.SetActive(False)
			SyncVascoFollowAlias()
			shipCtrl.SyncShipState()
			Return
		Else
			bWaitingShipPrep = False
		EndIf
	EndIf
	If st == 20 || st == 30 || st == 40
		SetObjectiveDisplayed(st, False)
		SetObjectiveDisplayed(st, True, True)
	EndIf
	Self.SetActive(True)
	SyncVascoFollowAlias()
	Actor pSync = Game.GetPlayer()
	If !IsPlayerInSpaceNow() && pSync && !pSync.IsInInterior()
		BringVascoCloseToPlayer(12.0)
	EndIf
	If st == 20 || st == 30
		StartTimer(2.0, TimerLocationPoll)
		CheckLocationProgression()
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If andRef && andRef.Is3DLoaded()
		SyncAndraphonBuildFlags(andRef)
		CheckOutpostPowerHealth(andRef, False)
	EndIf
	If st >= 20 && st <= 110 && st != 90 && !IsObjectiveCompleted(st) && !IsObjectiveDisplayed(st)
		SetObjectiveDisplayed(st, True, True)
		Self.SetActive(True)
	EndIf
	If st == 70
		StartTimer(2.5, TimerCargoLinkPoll)
		CheckInterSystemCargoLinkState()
	EndIf
	If st == 95 && andRef && andRef.Is3DLoaded()
		If CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			ClearAct3SupplyMission()
			Utility.Wait(0.5)
			AdvanceToStage(100)
			Return
		ElseIf CountTurretsAtOutpost(andRef, False) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			Debug.Notification("Defensas detectadas, pero falta energía en Andraphon: añade un generador para activar las torretas.")
			CheckOutpostPowerHealth(andRef, True)
		EndIf
	EndIf
	If st == 50 || st == 55 || st == 60 || st == 70 || st == 80 || st == 95
		If !AreStageBuildingsComplete(st) && !HasMaterialsForAct3Stage(st)
			If !bSupplyNotifiedThisLoad && !Utility.IsGameMenuPaused()
				bSupplyNotifiedThisLoad = True
				EvaluateAct3Materials(st, True, True)
			Else
				bPendingSupplyPopup = True
				EvaluateAct3Materials(st, False, True)
			EndIf
		Else
			EvaluateAct3Materials(st, False, True)
		EndIf
	ElseIf st == 65
		CheckAndraphonFuelLink()
	ElseIf st == 85
		StartTimer(2.5, TimerCrewPoll)
		EvaluateCrewStage(False)
	ElseIf st == 90
		EvaluateDefenseResearchGate(False)
	ElseIf st == 100
		If andRef && andRef.Is3DLoaded()
			If !bRaidSpawned
				LaunchCrimsonFleetRaid()
			Else
				StartTimer(3.0, TimerRaidPoll)
				CheckRaidCompletion()
			EndIf
		EndIf
	EndIf
EndFunction

Bool Function IsPlayerInSpaceNow()
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !p || !ship || ship.IsLanded()
		Return False
	EndIf
	Return ship.IsInSpace() || p.IsInSpace()
EndFunction

Bool Function IsPlayerInSpaceOrbitOf(Location akBody, Location akOrbit)
	If !IsPlayerInSpaceNow()
		Return False
	EndIf
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If akOrbit && ((ship && ship.IsInLocation(akOrbit)) || (p && p.IsInLocation(akOrbit)))
		Return True
	EndIf
	If akBody && ((ship && ship.IsInLocation(akBody)) || (p && p.IsInLocation(akBody)))
		Return True
	EndIf
	If akBody && ship && ship.GetCurrentPlanet() && ship.GetCurrentPlanet() == akBody.GetCurrentPlanet()
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsPlayerLandedOn(Location akBody, Location akSurface)
	Actor p = Game.GetPlayer()
	If !p || IsPlayerInSpaceNow()
		Return False
	EndIf
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If akSurface && (p.IsInLocation(akSurface) || (ship && ship.IsInLocation(akSurface)))
		Return True
	EndIf
	If akBody && (p.IsInLocation(akBody) || (ship && ship.IsInLocation(akBody)))
		Return True
	EndIf
	Return False
EndFunction

Function CheckLocationProgression()
	Int st = GetStage()
	If st < 20 || st >= 120 || bAdvancingStage || bIntroBusy || bWaitingShipPrep
		Return
	EndIf
	Actor pLoc = Game.GetPlayer()
	If !IsPlayerInSpaceNow() && pLoc && !pLoc.IsInInterior() && IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
		BringVascoCloseToPlayer(12.0)
	EndIf
	If st == 20
		If IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
			AdvanceToStage(40)
		ElseIf IsPlayerInSpaceOrbitOf(LocAndraphon, LocAndraphonOrbit)
			AdvanceToStage(30)
		ElseIf !bNotifiedNarionSystem && IsPlayerInSpaceNow()
			Actor p = Game.GetPlayer()
			SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
			If LocNarion && ((ship && ship.IsInLocation(LocNarion)) || (p && p.IsInLocation(LocNarion)))
				bNotifiedNarionSystem = True
				Debug.Notification("Sistema Narion: abre el Mapa Estelar -> planeta Sumati -> luna Andraphon.")
			EndIf
		EndIf
	ElseIf st == 30
		If IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
			AdvanceToStage(40)
		EndIf
	ElseIf st == 100 && !bRaidSpawned
		ObjectReference andRefRaid = Alias_AndraphonOutpost.GetRef()
		If andRefRaid && andRefRaid.Is3DLoaded() && IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
			LaunchCrimsonFleetRaid()
		EndIf
	ElseIf st == 70
		If !IsObjectiveCompleted(70) && !IsObjectiveDisplayed(70)
			SetObjectiveDisplayed(70, True, True)
			Self.SetActive(True)
		EndIf
		ObjectReference partRefLoc = GetActiveOutpostForStage(70)
		If (partRefLoc && partRefLoc.Is3DLoaded()) || IsPlayerLandedOn(LocZamka, None)
			CheckInterSystemCargoLinkState()
			If GetStage() == 70 && !bWaitingSupply && !AreStageBuildingsComplete(70) && !HasMaterialsForAct3Stage(70)
				ActivateAct3SupplyMission(70, True, True, True)
			EndIf
		EndIf
	ElseIf st == 80 || st == 95
		ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
		If andRef && IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface)
			SyncAndraphonBuildFlags(andRef)
			If AreStageBuildingsComplete(st)
				If st == 80
					AdvanceToStage(85)
				ElseIf !bInWorkshopMode
					AdvanceToStage(100)
				Else
					PendingPostWorkshopBriefStage = 100
				EndIf
			Else
				EvaluateAct3Materials(st, False, True)
			EndIf
		EndIf
	EndIf
EndFunction

; ============================================================================
; Deteccion de modulos en Andraphon (SIEMPRE excluyendo OutpostBeaconActivator)
; ============================================================================
Bool Function IsOutpostBeaconRef(ObjectReference akRef)
	If !akRef
		Return False
	EndIf
	If akRef == Alias_AndraphonOutpost.GetRef() || akRef == Alias_PartnerOutpost.GetRef()
		Return True
	EndIf
	Return FormOutpostBeacon != None && akRef.GetBaseObject() == FormOutpostBeacon
EndFunction

Bool Function HasNonBeaconRefWithKeyword(ObjectReference akOutpost, Keyword akKwd)
	If !akOutpost || !akKwd || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 240.0)
	If !refs || refs.Length == 0
		Return False
	EndIf
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Bool Function IsHe3HarvesterRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormHe3Harvester && b == FormHe3Harvester) || (FormHe3AtmHarvester && b == FormHe3AtmHarvester)
		Return True
	EndIf
	Return KwdHarvesters != None && akRef.HasKeyword(KwdHarvesters)
EndFunction

Bool Function IsPowerRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Return (KwdOutpostPowerObj != None && akRef.HasKeyword(KwdOutpostPowerObj)) || (KwdPower != None && akRef.HasKeyword(KwdPower))
EndFunction

Bool Function IsGasStorageRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (FormGasStorageSm && b == FormGasStorageSm) || (FormGasStorageMed && b == FormGasStorageMed) || (FormGasStorageLarge && b == FormGasStorageLarge)
EndFunction

Bool Function IsInterCargoLinkRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormInterCargoLinkMarker && b == FormInterCargoLinkMarker) || (FormInterCargoLinkIn && b == FormInterCargoLinkIn) || (FormInterCargoLinkOut && b == FormInterCargoLinkOut)
		Return True
	EndIf
	Return KwdCargoLinkFueled != None && akRef.HasKeyword(KwdCargoLinkFueled)
EndFunction

Bool Function IsCrewStationRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Return (KwdCrewStation != None && akRef.HasKeyword(KwdCrewStation)) || (KwdCrewMgmt != None && akRef.HasKeyword(KwdCrewMgmt))
EndFunction

Bool Function IsTurretRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormTurretBallistic && b == FormTurretBallistic) || (FormTurretLaser && b == FormTurretLaser)
		Return True
	EndIf
	Return KwdTurret != None && akRef.HasKeyword(KwdTurret)
EndFunction

Bool Function IsSecurityBotRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If FormMiniBotSecurity && b == FormMiniBotSecurity
		Return True
	EndIf
	If KwdSecurityBot && akRef.HasKeyword(KwdSecurityBot)
		Return True
	EndIf
	Return KwdOutpostRobot != None && akRef.HasKeyword(KwdOutpostRobot)
EndFunction

Bool Function HasHe3ExtractorAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If FormHe3Harvester && Game.FindClosestReferenceOfTypeFromRef(FormHe3Harvester, akOutpost, 240.0) != None
		Return True
	EndIf
	If FormHe3AtmHarvester && Game.FindClosestReferenceOfTypeFromRef(FormHe3AtmHarvester, akOutpost, 240.0) != None
		Return True
	EndIf
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdHarvesters)
EndFunction

Bool Function HasPowerAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdOutpostPowerObj) || HasNonBeaconRefWithKeyword(akOutpost, KwdPower)
EndFunction

Bool Function HasGasStorageAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	Return (FormGasStorageSm && Game.FindClosestReferenceOfTypeFromRef(FormGasStorageSm, akOutpost, 240.0) != None) \
		|| (FormGasStorageMed && Game.FindClosestReferenceOfTypeFromRef(FormGasStorageMed, akOutpost, 240.0) != None) \
		|| (FormGasStorageLarge && Game.FindClosestReferenceOfTypeFromRef(FormGasStorageLarge, akOutpost, 240.0) != None)
EndFunction

Bool Function HasInterCargoLinkAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If FormInterCargoLinkMarker && Game.FindClosestReferenceOfTypeFromRef(FormInterCargoLinkMarker, akOutpost, 240.0) != None
		Return True
	EndIf
	If FormInterCargoLinkOut && Game.FindClosestReferenceOfTypeFromRef(FormInterCargoLinkOut, akOutpost, 240.0) != None
		Return True
	EndIf
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdCargoLinkFueled)
EndFunction

Bool Function HasCrewStationAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If AVSpaceshipCrewSlots && akOutpost.GetValueInt(AVSpaceshipCrewSlots) >= 1
		Return True
	EndIf
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdCrewStation) || HasNonBeaconRefWithKeyword(akOutpost, KwdCrewMgmt)
EndFunction

Int Function CountTurretsByFormExcludingKeyword(ObjectReference akOutpost, Form akTurretForm, Bool abPoweredOnly, Bool abOutpostPowered)
	If !akOutpost || !akTurretForm
		Return 0
	EndIf
	ObjectReference[] arr = akOutpost.FindAllReferencesOfType(akTurretForm, 240.0)
	If !arr
		Return 0
	EndIf
	Int hits = 0
	Int i = 0
	While i < arr.Length
		ObjectReference r = arr[i]
		If r != None && !r.IsDisabled() && !r.IsDeleted()
			If !KwdTurret || !r.HasKeyword(KwdTurret)
				If !abPoweredOnly || r.IsPowered() || abOutpostPowered
					hits += 1
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	Return hits
EndFunction

Int Function CountTurretsAtOutpost(ObjectReference akOutpost, Bool abPoweredOnly = False)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	Bool outpostPowered = False
	Float[] ptot = GetOutpostPowerTotals(akOutpost)
	If ptot && ptot.Length >= 2 && ptot[0] > 0.0 && ptot[0] >= ptot[1]
		outpostPowered = True
	EndIf
	Int count = 0
	If KwdTurret
		ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(KwdTurret, 240.0)
		If refs
			Int i = 0
			While i < refs.Length
				ObjectReference r = refs[i]
				If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
					If !abPoweredOnly || r.IsPowered() || outpostPowered
						count += 1
					EndIf
				EndIf
				i += 1
			EndWhile
		EndIf
	EndIf
	count += CountTurretsByFormExcludingKeyword(akOutpost, FormTurretBallistic, abPoweredOnly, outpostPowered)
	count += CountTurretsByFormExcludingKeyword(akOutpost, FormTurretLaser, abPoweredOnly, outpostPowered)
	count += CountTurretsByFormExcludingKeyword(akOutpost, FormTurretLaserCompact, abPoweredOnly, outpostPowered)
	count += CountTurretsByFormExcludingKeyword(akOutpost, FormTurretBallistic2, abPoweredOnly, outpostPowered)
	count += CountTurretsByFormExcludingKeyword(akOutpost, FormTurretLaser2, abPoweredOnly, outpostPowered)
	Return count
EndFunction

Bool Function HasSecurityMiniBotAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If FormMiniBotSecurity && Game.FindClosestReferenceOfTypeFromRef(FormMiniBotSecurity, akOutpost, 240.0) != None
		Return True
	EndIf
	If HasNonBeaconRefWithKeyword(akOutpost, KwdSecurityBot)
		Return True
	EndIf
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdOutpostRobot)
EndFunction

Function SyncAndraphonBuildFlags(ObjectReference akOutpost)
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return
	EndIf
	bHasHe3Extractor = HasHe3ExtractorAtOutpost(akOutpost)
	bHasPower = HasPowerAtOutpost(akOutpost)
	bHasGasStorage = HasGasStorageAtOutpost(akOutpost)
	bHasInterCargoLink = HasInterCargoLinkAtOutpost(akOutpost)
	bHasCrewStation = HasCrewStationAtOutpost(akOutpost)
EndFunction

; ============================================================================
; Vigilancia energetica real (heredada v0.8.5, + torretas en Acto III)
; ============================================================================
Bool Function HasUnpoweredInArray(ObjectReference[] akRefs, ObjectReference akOutpost)
	If !akRefs || akRefs.Length == 0
		Return False
	EndIf
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			If !r.IsPowered()
				Return True
			EndIf
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Float Function SumActorValueInArray(ObjectReference[] akRefs, ObjectReference akOutpost, ActorValue akAV)
	If !akRefs || akRefs.Length == 0 || !akAV
		Return 0.0
	EndIf
	Float total = 0.0
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			total += r.GetValue(akAV)
		EndIf
		i += 1
	EndWhile
	Return total
EndFunction

Bool Function HasUnpoweredMachineAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If KwdHarvesters && HasUnpoweredInArray(akOutpost.FindAllReferencesWithKeyword(KwdHarvesters, 240.0), akOutpost)
		Return True
	EndIf
	If KwdTurret && HasUnpoweredInArray(akOutpost.FindAllReferencesWithKeyword(KwdTurret, 240.0), akOutpost)
		Return True
	EndIf
	Return False
EndFunction

Float[] Function GetOutpostPowerTotals(ObjectReference akOutpost)
	ResolveRuntimeForms()
	Float[] res = new Float[2]
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return res
	EndIf
	If AVPowerGenerated
		res[0] = akOutpost.GetValue(AVPowerGenerated)
	EndIf
	If AVPowerRequired
		res[1] = akOutpost.GetValue(AVPowerRequired)
	EndIf
	If res[1] <= 0.0
		Float sumGen = 0.0
		Float sumReq = 0.0
		If KwdOutpostPowerObj && AVPowerGenerated
			sumGen = SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdOutpostPowerObj, 240.0), akOutpost, AVPowerGenerated)
		EndIf
		If AVPowerRequired
			If KwdHarvesters
				sumReq += SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdHarvesters, 240.0), akOutpost, AVPowerRequired)
			EndIf
			If KwdTurret
				sumReq += SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdTurret, 240.0), akOutpost, AVPowerRequired)
			EndIf
		EndIf
		If sumGen > res[0]
			res[0] = sumGen
		EndIf
		If sumReq > res[1]
			res[1] = sumReq
		EndIf
	EndIf
	Return res
EndFunction

Bool Function IsOutpostInPowerDeficit(ObjectReference akOutpost)
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	Float[] totals = GetOutpostPowerTotals(akOutpost)
	If totals[1] > 0.0
		Return totals[0] < totals[1]
	EndIf
	Return HasUnpoweredMachineAtOutpost(akOutpost)
EndFunction

Function CheckOutpostPowerHealth(ObjectReference akOutpost, Bool abShowPopup = True)
	If !akOutpost || !akOutpost.Is3DLoaded() || bAdvancingStage || bMenuBusy || bIntroBusy || GetStage() >= 100
		Return
	EndIf
	If IsOutpostInPowerDeficit(akOutpost)
		If !bPowerAlertActive
			bPowerAlertActive = True
			Float[] totals = GetOutpostPowerTotals(akOutpost)
			If abShowPopup && !bInWorkshopMode
				Message mPow = Game.GetFormFromFile(0x00000A83, "ElSecretoDeVasco.esm") as Message
				If mPow
					mPow.Show(totals[0], totals[1])
				EndIf
			EndIf
			Topic topDef = Game.GetFormFromFile(0x00000A75, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topDef, True)
		EndIf
	Else
		If bPowerAlertActive
			bPowerAlertActive = False
			Topic topRest = Game.GetFormFromFile(0x00000A76, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topRest, True)
		EndIf
	EndIf
EndFunction

; ============================================================================
; Conteo de recursos + requisitos por edificio restante
; ============================================================================
Int Function SumOutpostContainerItem(ObjectReference akOutpost, Form akContainerBase, Form akItem)
	If !akOutpost || !akContainerBase || !akItem || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesOfType(akContainerBase, 240.0)
	If !refs
		Return 0
	EndIf
	Int total = 0
	Int i = 0
	While i < refs.Length
		If refs[i]
			total += refs[i].GetItemCount(akItem)
		EndIf
		i += 1
	EndWhile
	Return total
EndFunction

Int Function GetTotalCount(Form akItem, ObjectReference akOutpost = None)
	Actor p = Game.GetPlayer()
	Int total = 0
	If p && akItem
		total += p.GetItemCount(akItem)
	EndIf
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship && akItem
		total += ship.GetItemCount(akItem)
	EndIf
	If akOutpost && akItem && akOutpost.Is3DLoaded()
		ResolveRuntimeForms()
		total += SumOutpostContainerItem(akOutpost, FormStorageSolidSm, akItem)
		total += SumOutpostContainerItem(akOutpost, FormStorageSolidMed, akItem)
		total += SumOutpostContainerItem(akOutpost, FormStorageSolidLarge, akItem)
		total += SumOutpostContainerItem(akOutpost, FormWarehouseSm, akItem)
		total += SumOutpostContainerItem(akOutpost, FormWarehouseMed, akItem)
		total += SumOutpostContainerItem(akOutpost, FormWarehouseLarge, akItem)
	EndIf
	Return total
EndFunction

Int Function CalcDeficit(Int aiReq, Int aiHave)
	If aiReq <= aiHave
		Return 0
	EndIf
	Return aiReq - aiHave
EndFunction

ObjectReference Function GetActiveOutpostForStage(Int aiStage)
	If aiStage == 90
		Return None ; Laboratorio toma inventario + nave
	ElseIf aiStage == 70
		SyncPartnerOutpostFromAct2()
		Return Alias_PartnerOutpost.GetRef()
	EndIf
	Return Alias_AndraphonOutpost.GetRef()
EndFunction

Int[] Function GetAct3RemainingRequirements(Int aiStage)
	; Indice:
	; 0=Al, 1=Fe, 2=Ni, 3=Cu, 4=Ti, 5=W, 6=Be, 7=Pb, 8=F, 9=Marcos, 10=ZeroWire, 11=CommRelay, 12=ReactiveGauge, 13=PositronBattery
	Int[] req = new Int[14]
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If andRef && andRef.Is3DLoaded()
		SyncAndraphonBuildFlags(andRef)
	EndIf
	If aiStage == 50
		If !bHasHe3Extractor
			req[0] = 5 ; Al
			req[2] = 4 ; Ni
			req[3] = 3 ; Cu
		EndIf
	ElseIf aiStage == 55
		If !bHasGasStorage
			req[9] = 3 ; Marcos
			req[3] = 6 ; Cu
			req[5] = 5 ; W
		EndIf
	ElseIf aiStage == 60
		If !bHasInterCargoLink
			req[1] = 20 ; Fe
			req[0] = 12 ; Al
			req[11] = 1 ; CommRelay
			req[12] = 3 ; ReactiveGauge
		EndIf
	ElseIf aiStage == 70
		ObjectReference partRef = GetActiveOutpostForStage(70)
		If (!partRef || !partRef.Is3DLoaded() || !HasInterCargoLinkAtOutpost(partRef)) && !IsAndraphonCargoLinkPaired()
			req[1] = 20 ; Fe
			req[0] = 12 ; Al
			req[11] = 1 ; CommRelay
			req[12] = 3 ; ReactiveGauge
		EndIf
	ElseIf aiStage == 80
		If !bHasCrewStation
			req[0] = 5 ; Al
			req[1] = 2 ; Fe
			req[2] = 3 ; Ni
		EndIf
	ElseIf aiStage == 90
		; Defensa de puestos 1: 30 Al, 10 Ti, 8 ZeroWire, 5 Cu, 5 F, 3 PositronBattery
		req[0] = 30
		req[4] = 10
		req[10] = 8
		req[3] = 5
		req[8] = 5
		req[13] = 3
	ElseIf aiStage == 95
		Int missingTurrets = 2 - CountTurretsAtOutpost(andRef, False)
		If missingTurrets < 0
			missingTurrets = 0
		EndIf
		; Base accesible: Torreta balistica (4 Fe, 2 Be, 3 Pb)
		req[1] = req[1] + (4 * missingTurrets)
		req[6] = req[6] + (2 * missingTurrets)
		req[7] = req[7] + (3 * missingTurrets)
		If !HasSecurityMiniBotAtOutpost(andRef)
			; Mini Bot de seguridad: 4 Al, 2 ZeroWire, 3 Be
			req[0] = req[0] + 4
			req[10] = req[10] + 2
			req[6] = req[6] + 3
		EndIf
	EndIf
	Return req
EndFunction

Bool Function HasMaterialsForAct3Stage(Int aiStage)
	ResolveRuntimeForms()
	ObjectReference andRef = GetActiveOutpostForStage(aiStage)
	Int[] req = GetAct3RemainingRequirements(aiStage)
	If req[0] > 0 && GetTotalCount(ResAluminum, andRef) < req[0]
		Return False
	EndIf
	If req[1] > 0 && GetTotalCount(ResIron, andRef) < req[1]
		Return False
	EndIf
	If req[2] > 0 && GetTotalCount(ResNickel, andRef) < req[2]
		Return False
	EndIf
	If req[3] > 0 && GetTotalCount(ResCopper, andRef) < req[3]
		Return False
	EndIf
	If req[4] > 0 && GetTotalCount(ResTitanium, andRef) < req[4]
		Return False
	EndIf
	If req[5] > 0 && GetTotalCount(ResTungsten, andRef) < req[5]
		Return False
	EndIf
	If req[6] > 0 && GetTotalCount(ResBeryllium, andRef) < req[6]
		Return False
	EndIf
	If req[7] > 0 && GetTotalCount(ResLead, andRef) < req[7]
		Return False
	EndIf
	If req[8] > 0 && GetTotalCount(ResFluorine, andRef) < req[8]
		Return False
	EndIf
	If req[9] > 0 && GetTotalCount(ResAdaptiveFrame, andRef) < req[9]
		Return False
	EndIf
	If req[10] > 0 && GetTotalCount(ResZeroWire, andRef) < req[10]
		Return False
	EndIf
	If req[11] > 0 && GetTotalCount(ResCommRelay, andRef) < req[11]
		Return False
	EndIf
	If req[12] > 0 && GetTotalCount(ResReactiveGauge, andRef) < req[12]
		Return False
	EndIf
	If req[13] > 0 && GetTotalCount(ResPositronBattery, andRef) < req[13]
		Return False
	EndIf
	Return True
EndFunction

Bool Function AreStageBuildingsComplete(Int aiStage)
	If aiStage == 70
		If IsAndraphonCargoLinkPaired()
			Return True
		EndIf
		ObjectReference partRef = GetActiveOutpostForStage(70)
		Return partRef != None && partRef.Is3DLoaded() && HasInterCargoLinkAtOutpost(partRef)
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If !andRef || !andRef.Is3DLoaded()
		Return False
	EndIf
	SyncAndraphonBuildFlags(andRef)
	If aiStage == 50
		Return bHasHe3Extractor
	ElseIf aiStage == 55
		Return bHasGasStorage && bLinkedHe3ToGas
	ElseIf aiStage == 60
		Return bHasInterCargoLink
	ElseIf aiStage == 80
		Return bHasCrewStation
	ElseIf aiStage == 95
		Return CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
	EndIf
	Return True
EndFunction

Bool Function IsTrackedAct3Resource(Form akBaseItem)
	If !akBaseItem
		Return False
	EndIf
	Return akBaseItem == ResIron || akBaseItem == ResAluminum || akBaseItem == ResNickel || akBaseItem == ResCopper || akBaseItem == ResTitanium || akBaseItem == ResTungsten || akBaseItem == ResBeryllium || akBaseItem == ResLead || akBaseItem == ResFluorine || akBaseItem == ResAdaptiveFrame || akBaseItem == ResZeroWire || akBaseItem == ResCommRelay || akBaseItem == ResReactiveGauge || akBaseItem == ResPositronBattery
EndFunction

Function ClearAct3SupplyMission()
	bWaitingSupply = False
	bPendingSupplyPopup = False
	bWaitingResearchSupply = False
	PausedSupplyStage = 0
	CancelTimer(TimerSupplyPoll)
	CancelTimer(TimerShortageCheck)
	If SupplyQuest
		SupplyQuest.SetObjectiveDisplayed(17, False)
		SupplyQuest.SetObjectiveDisplayed(18, False)
		SupplyQuest.SetObjectiveDisplayed(19, False)
		SupplyQuest.SetObjectiveDisplayed(22, False)
		SupplyQuest.SetObjectiveDisplayed(23, False)
		SupplyQuest.SetObjectiveDisplayed(24, False)
		SupplyQuest.SetObjectiveDisplayed(20, False)
		SupplyQuest.SetObjectiveDisplayed(21, False)
		SupplyQuest.SetObjectiveDisplayed(30, False)
		SupplyQuest.SetObjectiveDisplayed(40, False)
		SupplyQuest.SetObjectiveDisplayed(41, False)
		SupplyQuest.SetActive(False)
	EndIf
EndFunction

Bool Function ShowMissingBreakdownMessage(Int aiStage)
	ResolveRuntimeForms()
	ObjectReference andRef = GetActiveOutpostForStage(aiStage)
	Int[] req = GetAct3RemainingRequirements(aiStage)
	Int al = GetTotalCount(ResAluminum, andRef)
	Int fe = GetTotalCount(ResIron, andRef)
	Int ni = GetTotalCount(ResNickel, andRef)
	Int cu = GetTotalCount(ResCopper, andRef)
	Int ti = GetTotalCount(ResTitanium, andRef)
	Int w = GetTotalCount(ResTungsten, andRef)
	Int be = GetTotalCount(ResBeryllium, andRef)
	Int pb = GetTotalCount(ResLead, andRef)
	Int f = GetTotalCount(ResFluorine, andRef)
	Int fr = GetTotalCount(ResAdaptiveFrame, andRef)
	Int zw = GetTotalCount(ResZeroWire, andRef)
	Int cr = GetTotalCount(ResCommRelay, andRef)
	Int rg = GetTotalCount(ResReactiveGauge, andRef)
	Int pbatt = GetTotalCount(ResPositronBattery, andRef)

	Int btn = 2
	If aiStage == 50
		Message m50 = GetAct3Message(0x00000D18)
		If m50
			btn = m50.Show(CalcDeficit(req[0], al) as Float, CalcDeficit(req[2], ni) as Float, CalcDeficit(req[3], cu) as Float)
		EndIf
	ElseIf aiStage == 55
		Message m55 = GetAct3Message(0x00000D19)
		If m55
			btn = m55.Show(CalcDeficit(req[9], fr) as Float, CalcDeficit(req[3], cu) as Float, CalcDeficit(req[5], w) as Float)
		EndIf
	ElseIf aiStage == 60 || aiStage == 70
		Message m60 = GetAct3Message(0x00000D1A)
		If m60
			btn = m60.Show(CalcDeficit(req[1], fe) as Float, CalcDeficit(req[0], al) as Float, CalcDeficit(req[11], cr) as Float, CalcDeficit(req[12], rg) as Float)
		EndIf
	ElseIf aiStage == 80
		Message m80 = GetAct3Message(0x00000D1B)
		If m80
			btn = m80.Show(CalcDeficit(req[0], al) as Float, CalcDeficit(req[1], fe) as Float, CalcDeficit(req[2], ni) as Float)
		EndIf
	ElseIf aiStage == 90
		Message m90 = GetAct3Message(0x00000D1C)
		If m90
			btn = m90.Show(CalcDeficit(req[0], al) as Float, CalcDeficit(req[4], ti) as Float, CalcDeficit(req[10], zw) as Float, CalcDeficit(req[3], cu) as Float, CalcDeficit(req[8], f) as Float, CalcDeficit(req[13], pbatt) as Float)
		EndIf
	ElseIf aiStage == 95
		Message m95 = GetAct3Message(0x00000D1D)
		If m95
			btn = m95.Show(CalcDeficit(req[0], al) as Float, CalcDeficit(req[1], fe) as Float, CalcDeficit(req[6], be) as Float, CalcDeficit(req[7], pb) as Float, CalcDeficit(req[10], zw) as Float)
		EndIf
	EndIf
	If btn == 0
		OrderMissingStageMaterialsByRadio(aiStage)
		Return True
	ElseIf btn == 1
		OpenRadioBarterStore()
		Return True
	EndIf
	Return True
EndFunction

Function RefreshSupplySubObjectives(Int aiStage, Bool abIncludeVendorMarkers = True)
	If !SupplyQuest
		Return
	EndIf
	SupplyQuest.SetObjectiveDisplayed(17, aiStage == 50, aiStage == 50)
	SupplyQuest.SetObjectiveDisplayed(18, aiStage == 55, aiStage == 55)
	SupplyQuest.SetObjectiveDisplayed(19, aiStage == 60 || aiStage == 70, aiStage == 60 || aiStage == 70)
	SupplyQuest.SetObjectiveDisplayed(22, aiStage == 80, aiStage == 80)
	SupplyQuest.SetObjectiveDisplayed(23, aiStage == 90, aiStage == 90)
	SupplyQuest.SetObjectiveDisplayed(24, aiStage == 95, aiStage == 95)
	SupplyQuest.SetObjectiveDisplayed(20, False)
	SupplyQuest.SetObjectiveDisplayed(21, False)
	SupplyQuest.SetObjectiveDisplayed(30, False)
	SupplyQuest.SetObjectiveDisplayed(40, False)
	SupplyQuest.SetObjectiveDisplayed(41, False)
EndFunction

Bool Function ActivateAct3SupplyMission(Int aiStage, Bool abShowMsg = True, Bool abSpeak = True, Bool abWithShopMarkers = True)
	If bWaitingSupply && PausedSupplyStage == aiStage
		If !IsObjectiveCompleted(aiStage)
			SetObjectiveDisplayed(aiStage, True, False)
		EndIf
		RefreshSupplySubObjectives(aiStage, abWithShopMarkers)
		Self.SetActive(True)
		StartTimer(2.0, TimerSupplyPoll)
		If abSpeak && !bAnnouncedRadioSupplyOnce
			bAnnouncedRadioSupplyOnce = True
			Topic tPauseRep = Game.GetFormFromFile(0x00000E14, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), tPauseRep, True)
		EndIf
		If abShowMsg
			Return ShowMissingBreakdownMessage(aiStage)
		EndIf
		Return False
	EndIf
	bWaitingSupply = True
	PausedSupplyStage = aiStage
	If aiStage == 90
		bWaitingResearchSupply = True
	Else
		bWaitingResearchSupply = False
	EndIf
	If !IsObjectiveCompleted(aiStage)
		SetObjectiveDisplayed(aiStage, True, False)
	EndIf
	RefreshSupplySubObjectives(aiStage, abWithShopMarkers)
	If SupplyQuest
		SupplyQuest.SetStage(10)
	EndIf
	Self.SetActive(True)
	If abSpeak && !bAnnouncedRadioSupplyOnce
		bAnnouncedRadioSupplyOnce = True
		Topic tPause = Game.GetFormFromFile(0x00000E14, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), tPause, True)
	EndIf
	StartTimer(2.0, TimerSupplyPoll)
	If abShowMsg
		Return ShowMissingBreakdownMessage(aiStage)
	EndIf
	Return False
EndFunction

Function EvaluateAct3Materials(Int aiStage, Bool abPlayReadyVoice = True, Bool abWithShopMarkers = True)
	If bEvaluatingSupply || aiStage >= 100
		Return
	EndIf
	bEvaluatingSupply = True
	ResolveRuntimeForms()
	If AreStageBuildingsComplete(aiStage)
		ClearAct3SupplyMission()
		bEvaluatingSupply = False
		Return
	EndIf
	If HasMaterialsForAct3Stage(aiStage)
		ClearAct3SupplyMission()
		SetObjectiveDisplayed(aiStage, True, True)
		Self.SetActive(True)
		If abPlayReadyVoice
			PlayAct3StageBriefing(aiStage)
		EndIf
	Else
		If bInWorkshopMode
			bPendingSupplyPopup = True
			ActivateAct3SupplyMission(aiStage, False, True, abWithShopMarkers)
		Else
			bPendingSupplyPopup = False
			ActivateAct3SupplyMission(aiStage, abPlayReadyVoice, abPlayReadyVoice, abWithShopMarkers)
		EndIf
	EndIf
	bEvaluatingSupply = False
EndFunction

Function CheckAct3SupplyResolved()
	If !bWaitingSupply
		Return
	EndIf
	Int st = PausedSupplyStage
	If st <= 0
		st = GetStage()
	EndIf
	If st == 90
		If IsDefense1Researched()
			ClearAct3SupplyMission()
			AdvanceToStage(95)
			Return
		EndIf
		If HasMaterialsForAct3Stage(90)
			ClearAct3SupplyMission()
			EvaluateDefenseResearchGate(True)
		EndIf
		Return
	EndIf
	If AreStageBuildingsComplete(st)
		ClearAct3SupplyMission()
		SetObjectiveDisplayed(st, True, True)
		Self.SetActive(True)
		Return
	EndIf
	If HasMaterialsForAct3Stage(st)
		ClearAct3SupplyMission()
		SetObjectiveDisplayed(st, True, True)
		Self.SetActive(True)
		Topic tResume = Game.GetFormFromFile(0x00000A68, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), tResume, True)
	EndIf
EndFunction

Function ScheduleReactiveShortageCheck(Float afDelay = 1.0)
	CancelTimer(TimerShortageCheck)
	StartTimer(afDelay, TimerShortageCheck)
EndFunction

Function CheckReactiveAct3Shortage()
	Int st = GetStage()
	Actor pShort = Game.GetPlayer()
	If bInWorkshopMode || bWaitingSupply || bWaitingResearch || bAdvancingStage || bIntroBusy || bMenuBusy || Utility.IsGameMenuPaused() || (pShort && pShort.GetSitState() != 0)
		Return
	EndIf
	If st == 50 || st == 55 || st == 60 || st == 70 || st == 80 || st == 95
		If !AreStageBuildingsComplete(st) && !HasMaterialsForAct3Stage(st)
			ActivateAct3SupplyMission(st, False, True, True)
		EndIf
	EndIf
EndFunction

; ============================================================================
; Etapa 65, 70, 85 y 90: Enlace He-3, Ruta Intersistema, Tripulacion y Defensa 1
; ============================================================================
Bool Function IsAndraphonCargoLinkPaired()
	ResolveRuntimeForms()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If andRef && andRef.Is3DLoaded() && FormInterCargoLinkMarker
		ObjectReference markerRef = Game.FindClosestReferenceOfTypeFromRef(FormInterCargoLinkMarker, andRef, 240.0)
		OutpostCargoLinkMarkerScript mk = markerRef as OutpostCargoLinkMarkerScript
		If mk && mk.isLinked
			Return True
		EndIf
	EndIf
	ObjectReference partRef = Alias_PartnerOutpost.GetRef()
	If partRef && partRef.Is3DLoaded() && FormInterCargoLinkMarker
		ObjectReference markerRef2 = Game.FindClosestReferenceOfTypeFromRef(FormInterCargoLinkMarker, partRef, 240.0)
		OutpostCargoLinkMarkerScript mk2 = markerRef2 as OutpostCargoLinkMarkerScript
		If mk2 && mk2.isLinked
			Return True
		EndIf
	EndIf
	Return False
EndFunction

Function CheckAndraphonFuelLink()
	If GetStage() != 65
		Return
	EndIf
	If bLinkedFuelHe3 || IsAndraphonCargoLinkPaired()
		bLinkedFuelHe3 = True
		AdvanceToStage(70)
	EndIf
EndFunction

Function CheckInterSystemCargoLinkState()
	If GetStage() != 70
		CancelTimer(TimerCargoLinkPoll)
		Return
	EndIf
	If IsAndraphonCargoLinkPaired()
		CancelTimer(TimerCargoLinkPoll)
		AdvanceToStage(80)
	EndIf
EndFunction

Int Function GetAssignedCrewAtAndraphonCount()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	SQ_CrewScript sqc = SQCrew as SQ_CrewScript
	If !andRef || !sqc
		Return 0
	EndIf
	Actor[] assigned = sqc.GetCrewAssignedToOutpost(andRef)
	If !assigned
		Return 0
	EndIf
	Return assigned.Length
EndFunction

Int Function GetNonVascoRecruitedCrewCount()
	SQ_CrewScript sqc = SQCrew as SQ_CrewScript
	If !sqc
		Return 0
	EndIf
	Actor vasco = GetVascoActor()
	Int count = 0
	RefCollectionAlias avail = sqc.Alias_Available as RefCollectionAlias
	If avail
		Int nAvail = avail.GetCount()
		Int i = 0
		While i < nAvail
			Actor a = avail.GetActorAt(i)
			If a != None && a != vasco && !a.IsDead()
				count += 1
			EndIf
			i += 1
		EndWhile
	EndIf
	If count == 0
		RefCollectionAlias actv = sqc.Alias_Active as RefCollectionAlias
		If actv
			Int nActv = actv.GetCount()
			Int j = 0
			While j < nActv
				Actor b = actv.GetActorAt(j)
				If b != None && b != vasco && !b.IsDead()
					count += 1
				EndIf
				j += 1
			EndWhile
		EndIf
	EndIf
	Return count
EndFunction

Int Function GetShipAssignedCrewCount()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !ship
		Return 0
	EndIf
	Actor[] sc = ship.GetAllCrewMembers()
	If !sc
		Return 0
	EndIf
	Return sc.Length
EndFunction

Function ClearCrewSubQuest()
	bWaitingCrewRecruit = False
	bCrewHiredPhase = False
	If CrewSubQuest
		CrewSubQuest.SetObjectiveDisplayed(10, False)
		CrewSubQuest.SetObjectiveDisplayed(11, False)
		CrewSubQuest.SetObjectiveDisplayed(12, False)
		CrewSubQuest.SetObjectiveDisplayed(20, False)
		CrewSubQuest.SetObjectiveDisplayed(21, False)
		CrewSubQuest.SetActive(False)
	EndIf
EndFunction

Function RepairCrewBarAliases()
	ResolveRuntimeForms()
	If !NyssaViewportRef
		Return
	EndIf
	If Alias_ViewportArea && Alias_ViewportArea.GetRef() != NyssaViewportRef
		Alias_ViewportArea.ForceRefTo(NyssaViewportRef)
	EndIf
	If CrewSubQuest
		ReferenceAlias crewViewport = CrewSubQuest.GetAlias(0) as ReferenceAlias
		If crewViewport && crewViewport.GetRef() != NyssaViewportRef
			crewViewport.ForceRefTo(NyssaViewportRef)
			If bWaitingCrewRecruit && !bCrewHiredPhase
				CrewSubQuest.SetObjectiveDisplayed(10, False)
				CrewSubQuest.SetObjectiveDisplayed(10, True, True)
			EndIf
		EndIf
	EndIf
	If bWaitingCrewRecruit && SupplyQuest
		SupplyQuest.SetObjectiveDisplayed(20, False)
		SupplyQuest.SetObjectiveDisplayed(21, False)
		SupplyQuest.SetObjectiveDisplayed(30, False)
		SupplyQuest.SetObjectiveDisplayed(40, False)
		SupplyQuest.SetObjectiveDisplayed(41, False)
	EndIf
EndFunction

Function EvaluateCrewStage(Bool abSpeak = True)
	If GetStage() != 85 || bAdvancingStage
		Return
	EndIf
	ResolveRuntimeForms()
	RepairCrewBarAliases()
	If GetAssignedCrewAtAndraphonCount() >= 1
		CancelTimer(TimerCrewPoll)
		SetObjectiveDisplayed(86, False)
		If bWaitingCrewRecruit
			If CrewSubQuest
				CrewSubQuest.SetObjectiveCompleted(10, True)
				CrewSubQuest.SetObjectiveDisplayed(11, False)
				CrewSubQuest.SetObjectiveCompleted(20, True)
				If GetShipAssignedCrewCount() >= 2
					CrewSubQuest.SetObjectiveCompleted(21, True)
				Else
					CrewSubQuest.SetObjectiveDisplayed(21, False)
				EndIf
				CrewSubQuest.SetStage(30)
				CrewSubQuest.CompleteQuest()
				CrewSubQuest.SetActive(False)
			EndIf
			bWaitingCrewRecruit = False
			bCrewHiredPhase = False
			If !bCrewSubRewarded
				bCrewSubRewarded = True
				Actor p = Game.GetPlayer()
				If p && ItemCredits
					p.AddItem(ItemCredits, 1500, False)
				EndIf
				Game.RewardPlayerXP(250, True)
			EndIf
			If !bInWorkshopMode
				SpeakLine(GetVascoActor(), GetAct3Topic(0x00000F22), True)
				Utility.Wait(11.8)
			EndIf
		EndIf
		AdvanceToStage(90)
		Return
	EndIf

	Int nonVasco = GetNonVascoRecruitedCrewCount()
	Int shipCrew = GetShipAssignedCrewCount()
	If nonVasco == 0
		Bool wasWaiting = bWaitingCrewRecruit
		bWaitingCrewRecruit = True
		bCrewHiredPhase = False
		SetObjectiveDisplayed(85, False)
		SetObjectiveDisplayed(86, False)
		If CrewSubQuest
			If !wasWaiting
				CrewSubQuest.SetStage(10)
			EndIf
			CrewSubQuest.SetObjectiveDisplayed(10, True, True)
			CrewSubQuest.SetObjectiveDisplayed(11, True, False)
			CrewSubQuest.SetObjectiveDisplayed(12, True, False)
			CrewSubQuest.SetObjectiveDisplayed(20, False)
			CrewSubQuest.SetObjectiveDisplayed(21, False)
			CrewSubQuest.SetActive(True)
		EndIf
		If abSpeak && !bInWorkshopMode
			SpeakLine(GetVascoActor(), GetAct3Topic(0x00000F20), True)
			Message mBrief = GetAct3Message(0x00000F00)
			If mBrief && mBrief.Show() == 0
				Message mGuide = GetAct3Message(0x00000F01)
				If mGuide
					mGuide.Show()
				EndIf
			EndIf
		EndIf
		StartTimer(2.5, TimerCrewPoll)
		Return
	EndIf

	If bWaitingCrewRecruit
		If !bCrewHiredPhase
			bCrewHiredPhase = True
			If CrewSubQuest
				CrewSubQuest.SetObjectiveCompleted(10, True)
				CrewSubQuest.SetObjectiveDisplayed(11, False)
				If nonVasco >= 2
					CrewSubQuest.SetObjectiveCompleted(12, True)
				Else
					CrewSubQuest.SetObjectiveDisplayed(12, False)
				EndIf
				CrewSubQuest.SetStage(20)
				CrewSubQuest.SetObjectiveDisplayed(20, True, True)
				If shipCrew >= 2
					CrewSubQuest.SetObjectiveCompleted(21, True)
				Else
					CrewSubQuest.SetObjectiveDisplayed(21, True, False)
				EndIf
				CrewSubQuest.SetActive(True)
			EndIf
			If !bInWorkshopMode
				SpeakLine(GetVascoActor(), GetAct3Topic(0x00000F21), True)
				Message mHow = GetAct3Message(0x00000F02)
				If mHow
					mHow.Show()
				EndIf
			EndIf
		ElseIf CrewSubQuest
			If nonVasco >= 2
				CrewSubQuest.SetObjectiveCompleted(12, True)
			EndIf
			If shipCrew >= 2
				CrewSubQuest.SetObjectiveCompleted(21, True)
			EndIf
		EndIf
		StartTimer(2.5, TimerCrewPoll)
		Return
	EndIf

	If abSpeak && !bInWorkshopMode
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0A), True)
	EndIf
	StartTimer(2.5, TimerCrewPoll)
EndFunction

Function CheckCrewAssignedState(Bool abOpenHintOnTimeout = False)
	If GetStage() != 85
		CancelTimer(TimerCrewPoll)
		Return
	EndIf
	EvaluateCrewStage(False)
	If GetStage() == 85 && !bWaitingCrewRecruit && abOpenHintOnTimeout && !bShownCrewSubObjective
		bShownCrewSubObjective = True
		SetObjectiveDisplayed(86, True, False)
	EndIf
EndFunction

Bool Function HasOutpostEngRank2()
	ResolveRuntimeForms()
	If IsDefense1Researched()
		Return True
	EndIf
	Actor p = Game.GetPlayer()
	If p && CondOutpostEngRank2
		Return CondOutpostEngRank2.IsTrue(p, None)
	EndIf
	Return False
EndFunction

Bool Function IsDefense1Researched()
	ResolveRuntimeForms()
	Return ProjOutpostDefense1 != None && Game.IsResearchComplete(ProjOutpostDefense1)
EndFunction

Function ClearAct3ResearchObjectives()
	bWaitingSkillRank2 = False
	bWaitingResearch = False
	CancelTimer(TimerResearchPoll)
	If ResearchQuest
		ResearchQuest.SetObjectiveDisplayed(30, False)
		ResearchQuest.SetObjectiveDisplayed(40, False)
		ResearchQuest.SetActive(False)
	EndIf
EndFunction

Function EvaluateDefenseResearchGate(Bool abSpeak = True)
	If GetStage() != 90 || bAdvancingStage
		Return
	EndIf
	ElSecretoDeVasco_Rank2Controller rank2Guard = GetRank2Controller()
	If rank2Guard && rank2Guard.IsGraduating()
		Return
	EndIf
	If IsDefense1Researched()
		ElSecretoDeVasco_Rank2Controller rank2Fin = GetRank2Controller()
		If rank2Fin && rank2Fin.IsRank2SubbranchActive()
			rank2Fin.HideAllRank2Objectives()
			rank2Fin.SetActive(False)
		EndIf
		ClearAct3ResearchObjectives()
		ClearAct3SupplyMission()
		AdvanceToStage(95)
		Return
	EndIf
	If !HasOutpostEngRank2()
		bWaitingSkillRank2 = True
		bWaitingResearch = False
		ClearAct3SupplyMission()
		SetObjectiveDisplayed(90, False)
		ElSecretoDeVasco_Rank2Controller rank2 = GetRank2Controller()
		If rank2 && !rank2.IsRank2SubbranchDone()
			If ResearchQuest
				ResearchQuest.SetObjectiveDisplayed(30, False)
				ResearchQuest.SetObjectiveDisplayed(40, False)
				ResearchQuest.SetActive(False)
			EndIf
			If !rank2.IsRank2SubbranchActive()
				rank2.StartRank2Subbranch(True)
			Else
				rank2.SyncAndraphonOutpostAlias()
			EndIf
			StartTimer(2.5, TimerResearchPoll)
			Return
		EndIf
		If ResearchQuest
			ResearchQuest.SetObjectiveDisplayed(30, True, True)
			ResearchQuest.SetObjectiveDisplayed(40, False)
			ResearchQuest.SetActive(True)
		EndIf
		If abSpeak
			SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0B), True)
			Message mSkill = GetAct3Message(0x00000D1E)
			If mSkill && !bInWorkshopMode
				mSkill.Show()
			EndIf
		EndIf
		StartTimer(2.5, TimerResearchPoll)
		Return
	EndIf
	ElSecretoDeVasco_Rank2Controller rank2Done = GetRank2Controller()
	If rank2Done && rank2Done.IsRank2SubbranchActive()
		rank2Done.GraduateRank2()
		Return
	EndIf
	Bool wasWaitingSkill = bWaitingSkillRank2
	Bool shouldNotify = abSpeak || wasWaitingSkill
	bWaitingSkillRank2 = False
	If !bWaitingResearch && !HasMaterialsForAct3Stage(90)
		bWaitingResearch = False
		If ResearchQuest
			ResearchQuest.SetObjectiveDisplayed(30, False)
			ResearchQuest.SetObjectiveDisplayed(40, False)
			ResearchQuest.SetActive(False)
		EndIf
		ActivateAct3SupplyMission(90, shouldNotify && !bInWorkshopMode, shouldNotify, False)
		Return
	EndIf
	ClearAct3SupplyMission()
	bWaitingResearch = True
	SetObjectiveDisplayed(90, False)
	If ResearchQuest
		ResearchQuest.SetObjectiveDisplayed(30, False)
		ResearchQuest.SetObjectiveDisplayed(40, True, True)
		ResearchQuest.SetActive(True)
	EndIf
	If shouldNotify && !bAnnouncedDefenseResearch
		bAnnouncedDefenseResearch = True
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0C), True)
	EndIf
	StartTimer(2.5, TimerResearchPoll)
EndFunction

; ============================================================================
; Etapa 100: Incursion real Flota Carmesi en Andraphon
; ============================================================================
ActorBase Function GetScaledCrimsonFleetBase(Int aiSlot)
	ResolveRuntimeForms()
	Int lvl = Game.GetPlayer().GetLevel() + aiSlot
	If lvl <= 6 && RaiderBaseTier1
		Return RaiderBaseTier1
	ElseIf lvl <= 12 && RaiderBaseTier2
		Return RaiderBaseTier2
	ElseIf lvl <= 20 && RaiderBaseTier3
		Return RaiderBaseTier3
	ElseIf lvl <= 30 && RaiderBaseTier4
		Return RaiderBaseTier4
	ElseIf lvl <= 42 && RaiderBaseTier5
		Return RaiderBaseTier5
	ElseIf RaiderBaseTier6
		Return RaiderBaseTier6
	EndIf
	Return RaiderBaseTier1
EndFunction

Actor Function SpawnOneRaiderAtOffset(ObjectReference akOutpost, Int aiSlot, Float afX, Float afY, Float afZ, ReferenceAlias akAlias)
	ActorBase ab = GetScaledCrimsonFleetBase(aiSlot)
	If !akOutpost || !ab
		Return None
	EndIf
	Float[] offsets = new Float[3]
	offsets[0] = afX
	offsets[1] = afY
	offsets[2] = afZ
	Actor r = akOutpost.PlaceActorAtMe(ab, 4, None, True, False, True, offsets, True)
	If r
		If akAlias
			akAlias.ForceRefTo(r)
		EndIf
		If AVAggression
			r.SetValue(AVAggression, 2.0)
		EndIf
		r.AttackOutpostObjects(akOutpost)
		r.StartCombat(Game.GetPlayer())
	EndIf
	Return r
EndFunction

Function LaunchCrimsonFleetRaid()
	If bRaidSpawned || GetStage() != 100
		Return
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If !andRef || !andRef.Is3DLoaded()
		Return
	EndIf
	bRaidSpawned = True
	Message mRaid = GetAct3Message(0x00000D21)
	If mRaid
		mRaid.Show()
	EndIf
	BringVascoCloseToPlayer(8.0)
	SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0E), True)
	SpawnOneRaiderAtOffset(andRef, 0, 46.0, 16.0, 2.0, Alias_Raider1)
	SpawnOneRaiderAtOffset(andRef, 1, -42.0, 28.0, 2.0, Alias_Raider2)
	SpawnOneRaiderAtOffset(andRef, 2, 14.0, -46.0, 2.0, Alias_Raider3)
	SetObjectiveDisplayed(100, True, True)
	Self.SetActive(True)
	StartTimer(3.0, TimerRaidPoll)
EndFunction

Bool Function IsRaiderAliveAndValid(ReferenceAlias akAlias, ObjectReference akOutpost)
	If !akAlias
		Return False
	EndIf
	Actor a = akAlias.GetActorReference()
	If !a || a.IsDisabled() || a.IsDeleted() || a.IsDead()
		Return False
	EndIf
	If akOutpost && akOutpost.Is3DLoaded() && a.GetDistance(akOutpost) > 130.0
		Float[] backOff = new Float[3]
		backOff[0] = 36.0
		backOff[1] = 12.0
		backOff[2] = 2.0
		a.MoveTo(akOutpost, backOff[0], backOff[1], backOff[2], False)
		a.AttackOutpostObjects(akOutpost)
		a.StartCombat(Game.GetPlayer())
	EndIf
	Return True
EndFunction

Function CheckRaidCompletion()
	If GetStage() != 100 || !bRaidSpawned
		CancelTimer(TimerRaidPoll)
		Return
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If andRef && !andRef.Is3DLoaded()
		Return
	EndIf
	Bool anyAlive = IsRaiderAliveAndValid(Alias_Raider1, andRef) || IsRaiderAliveAndValid(Alias_Raider2, andRef) || IsRaiderAliveAndValid(Alias_Raider3, andRef)
	If !anyAlive
		CancelTimer(TimerRaidPoll)
		Alias_Raider1.Clear()
		Alias_Raider2.Clear()
		Alias_Raider3.Clear()
		AdvanceToStage(110)
	EndIf
EndFunction

; ============================================================================
; Maquina de estados, discursos y recompensa final
; ============================================================================
Function PlayAct3StageBriefing(Int aiStage)
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf
	If aiStage == 30
		SpeakLine(vasco, GetAct3Topic(0x00000E02), True)
	ElseIf aiStage == 40
		SpeakLine(vasco, GetAct3Topic(0x00000E03), True)
	ElseIf aiStage == 50
		SpeakLine(vasco, GetAct3Topic(0x00000E04), True)
	ElseIf aiStage == 55
		SpeakLine(vasco, GetAct3Topic(0x00000E05), True)
	ElseIf aiStage == 60
		SpeakLine(vasco, GetAct3Topic(0x00000E06), True)
	ElseIf aiStage == 65
		SpeakLine(vasco, GetAct3Topic(0x00000E07), True)
	ElseIf aiStage == 70
		SpeakLine(vasco, GetAct3Topic(0x00000E08), True)
	ElseIf aiStage == 80
		SpeakLine(vasco, GetAct3Topic(0x00000E09), True)
	ElseIf aiStage == 85
		EvaluateCrewStage(True)
	ElseIf aiStage == 90
		EvaluateDefenseResearchGate(True)
	ElseIf aiStage == 95
		SpeakLine(vasco, GetAct3Topic(0x00000E0D), True)
	ElseIf aiStage == 100
		LaunchCrimsonFleetRaid()
	EndIf
EndFunction

Function GrantOrMigrateAct3CarryBonus(Bool abIsLegacyMigration)
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf
	Spell ab3 = Game.GetFormFromFile(0x0000081C, "ElSecretoDeVasco.esm") as Spell
	If !ab3
		Return
	EndIf
	If !p.HasSpell(ab3)
		If abIsLegacyMigration && AVCarryWeight
			p.ModValue(AVCarryWeight, -25.0)
		EndIf
		p.AddSpell(ab3, False)
	EndIf
	bLegacyCarryWeightMigrated = True
EndFunction

Function GrantAct3Reward()
	If bAct3RewardGranted
		Return
	EndIf
	bAct3RewardGranted = True
	Actor p = Game.GetPlayer()
	Actor vasco = GetVascoActor()
	ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
	If mainCtrl
		mainCtrl.ReleaseVascoMissionSilence(True, False)
	ElseIf vasco
		vasco.SetValue(AVLockedIn, 0.0)
	EndIf
	GlobalVariable globLock = Game.GetFormFromFile(0x002C5A92, "Starfield.esm") as GlobalVariable
	If globLock
		globLock.SetValue(0.0)
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If andRef && AVHarvesterRateMult
		andRef.ModValue(AVHarvesterRateMult, 0.15)
	EndIf
	If p
		GrantOrMigrateAct3CarryBonus(False)
		If ItemCredits
			p.AddItem(ItemCredits, 18000, False)
		EndIf
		If FinalArchiveNote
			p.AddItem(FinalArchiveNote, 1, False)
		EndIf
		Game.RewardPlayerXP(2000, True)
	EndIf
	RefreshDailyVendorCycleIfNeeded()
EndFunction

Function CompletePreviousObjectivesBefore(Int aiNewStage)
	If aiNewStage >= 30
		SetObjectiveCompleted(20, True)
	EndIf
	If aiNewStage >= 40
		SetObjectiveCompleted(30, True)
	EndIf
	If aiNewStage >= 50
		SetObjectiveCompleted(40, True)
	EndIf
	If aiNewStage >= 55
		SetObjectiveCompleted(50, True)
	EndIf
	If aiNewStage >= 60
		SetObjectiveCompleted(55, True)
	EndIf
	If aiNewStage >= 65
		SetObjectiveCompleted(60, True)
	EndIf
	If aiNewStage >= 70
		SetObjectiveCompleted(65, True)
	EndIf
	If aiNewStage >= 80
		SetObjectiveCompleted(70, True)
	EndIf
	If aiNewStage >= 85
		SetObjectiveCompleted(80, True)
	EndIf
	If aiNewStage >= 90
		SetObjectiveCompleted(85, True)
		SetObjectiveDisplayed(86, False)
		ClearCrewSubQuest()
	EndIf
	If aiNewStage >= 95
		SetObjectiveCompleted(90, True)
		ClearAct3ResearchObjectives()
	EndIf
	If aiNewStage >= 100
		SetObjectiveCompleted(95, True)
	EndIf
	If aiNewStage >= 110
		SetObjectiveCompleted(100, True)
	EndIf
	If aiNewStage >= 120
		SetObjectiveCompleted(110, True)
	EndIf
EndFunction

Function AdvanceToStage(Int aiNewStage)
	Int cur = GetStage()
	If cur >= aiNewStage || bAdvancingStage
		Return
	EndIf
	bAdvancingStage = True
	ClearAct3SupplyMission()
	CancelTimer(TimerCrewPoll)
	CancelTimer(TimerCargoLinkPoll)
	CancelTimer(TimerResearchPoll)
	CancelTimer(TimerLocationPoll)
	CompletePreviousObjectivesBefore(aiNewStage)

	SetStage(aiNewStage)
	If aiNewStage < 120
		SetObjectiveDisplayed(aiNewStage, True, True)
		Self.SetActive(True)
	EndIf
	SyncVascoFollowAlias()

	If aiNewStage == 30 || aiNewStage == 40
		If aiNewStage == 30
			StartTimer(2.0, TimerLocationPoll)
		EndIf
		Utility.Wait(0.4)
		PlayAct3StageBriefing(aiNewStage)
	ElseIf aiNewStage == 50 || aiNewStage == 55 || aiNewStage == 60 || aiNewStage == 80 || aiNewStage == 95
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = aiNewStage
		Else
			Utility.Wait(0.4)
			EvaluateAct3Materials(aiNewStage, True, True)
		EndIf
	ElseIf aiNewStage == 65
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 65
		Else
			Utility.Wait(0.4)
			PlayAct3StageBriefing(65)
		EndIf
	ElseIf aiNewStage == 70
		StartTimer(2.5, TimerCargoLinkPoll)
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 70
		Else
			Utility.Wait(0.4)
			PlayAct3StageBriefing(70)
			If !AreStageBuildingsComplete(70) && !HasMaterialsForAct3Stage(70)
				ActivateAct3SupplyMission(70, True, False, True)
			EndIf
		EndIf
	ElseIf aiNewStage == 85
		bShownCrewSubObjective = False
		StartTimer(2.5, TimerCrewPoll)
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 85
		Else
			Utility.Wait(0.4)
			EvaluateCrewStage(True)
		EndIf
	ElseIf aiNewStage == 90
		bAdvancingStage = False
		Utility.Wait(0.4)
		EvaluateDefenseResearchGate(True)
		Return
	ElseIf aiNewStage == 100
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 100
		Else
			Utility.Wait(0.5)
			LaunchCrimsonFleetRaid()
		EndIf
	ElseIf aiNewStage >= 110
		Actor vasco = GetVascoActor()
		Actor p = Game.GetPlayer()
		BringVascoCloseToPlayer(4.0)
		Utility.Wait(0.4)
		SpeakLine(vasco, GetAct3Topic(0x00000E0F), True)
		Utility.Wait(8.5)
		If p
			Topic tEpi = GetAct3Topic(0x00000E10)
			If tEpi
				p.Say(tEpi, None, True)
				Utility.Wait(5.5)
			EndIf
		EndIf
		SpeakLine(vasco, GetAct3Topic(0x00000E11), True)
		Utility.Wait(15.8)
		SpeakLine(vasco, GetAct3Topic(0x00000E12), True)
		Utility.Wait(24.6)
		GrantAct3Reward()
		SetStage(120)
		CompletePreviousObjectivesBefore(120)
		CompleteQuest()
		SyncVascoFollowAlias()
		MsgAct3Complete.Show()
	EndIf

	bAdvancingStage = False
EndFunction

; ============================================================================
; Eventos remotos
; ============================================================================
Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayer()
		If PendingPostWorkshopBriefStage > 0
			Int st = GetStage()
			If st == PendingPostWorkshopBriefStage
				PendingPostWorkshopBriefStage = 0
				bInWorkshopMode = False
				If st == 50 || st == 55 || st == 60 || st == 70 || st == 80 || st == 95
					EvaluateAct3Materials(st, True, True)
				Else
					PlayAct3StageBriefing(st)
				EndIf
			Else
				PendingPostWorkshopBriefStage = 0
			EndIf
		EndIf
		CheckLocationProgression()
	EndIf
EndEvent

Event SpaceshipReference.OnLocationChange(SpaceshipReference akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayerHomeSpaceShip()
		CheckLocationProgression()
	EndIf
EndEvent

Event SpaceshipReference.OnShipScan(SpaceshipReference akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	Int st = GetStage()
	If st == 30 && aPlanet && LocAndraphon && aPlanet.GetCurrentPlanet() == LocAndraphon.GetCurrentPlanet() && !bAnnouncedAndraphonOrbit
		bAnnouncedAndraphonOrbit = True
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E02), True)
	EndIf
EndEvent

Event SpaceshipReference.OnShipLanding(SpaceshipReference akSender, bool abComplete)
	If abComplete
		CheckLocationProgression()
	EndIf
EndEvent

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterEvents()
	If GetStage() >= 120 && !IsCompleted()
		CompleteQuest()
	EndIf
	CheckLocationProgression()
EndEvent

Event Actor.OnExitShipInterior(Actor akSender, ObjectReference akShip)
	Int st = GetStage()
	If akSender == Game.GetPlayer() && st >= 20 && st < 120 && !IsPlayerInSpaceNow() && !akSender.IsInInterior()
		CheckLocationProgression()
		BringVascoCloseToPlayer(10.0)
	EndIf
EndEvent

Event Actor.OnOutpostPlaced(Actor akSource, ObjectReference akOutpostBeacon)
	Int st = GetStage()
	If !akOutpostBeacon || st < 20 || st >= 120
		Return
	EndIf
	If st <= 40 && (akOutpostBeacon.IsInLocation(LocAndraphonSurface) || akOutpostBeacon.IsInLocation(LocAndraphon) || IsPlayerLandedOn(LocAndraphon, LocAndraphonSurface))
		Alias_AndraphonOutpost.ForceRefTo(akOutpostBeacon)
		BringVascoCloseToPlayer(12.0)
		SyncVascoFollowAlias()
		If bAct3RewardGranted && AVHarvesterRateMult
			akOutpostBeacon.ModValue(AVHarvesterRateMult, 0.15)
		EndIf
		AdvanceToStage(50)
	ElseIf !Alias_PartnerOutpost.GetRef() && akOutpostBeacon != Alias_AndraphonOutpost.GetRef()
		Alias_PartnerOutpost.ForceRefTo(akOutpostBeacon)
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopMode(ReferenceAlias akSource, Bool aStart)
	bInWorkshopMode = aStart
	Int st = GetStage()
	If aStart
		CancelTimer(TimerShortageCheck)
		Return
	EndIf
	If akSource == Alias_AndraphonOutpost
		ObjectReference andRef = akSource.GetRef()
		SyncAndraphonBuildFlags(andRef)
		If st == 95 && CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			PendingPostWorkshopBriefStage = 0
			ClearAct3SupplyMission()
			AdvanceToStage(100)
			Return
		ElseIf st == 95 && CountTurretsAtOutpost(andRef, False) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			Debug.Notification("Defensas detectadas, pero falta energía en Andraphon: añade un generador para activar las torretas.")
			CheckOutpostPowerHealth(andRef, True)
		EndIf
		If bPendingSupplyPopup && bWaitingSupply && PausedSupplyStage > 0
			bPendingSupplyPopup = False
			Utility.Wait(0.35)
			If !bAnnouncedRadioSupplyOnce
				bAnnouncedRadioSupplyOnce = True
				BringVascoCloseToPlayer(12.0)
				Topic tPauseExit = Game.GetFormFromFile(0x00000E14, "ElSecretoDeVasco.esm") as Topic
				SpeakLine(GetVascoActor(), tPauseExit, True)
			EndIf
			If !Utility.IsGameMenuPaused()
				ShowMissingBreakdownMessage(PausedSupplyStage)
			EndIf
			If st < 100
				CheckOutpostPowerHealth(andRef, True)
			EndIf
			Return
		EndIf
		If PendingPostWorkshopBriefStage > 0 && st == PendingPostWorkshopBriefStage
			Int briefSt = PendingPostWorkshopBriefStage
			PendingPostWorkshopBriefStage = 0
			Utility.Wait(0.4)
			If briefSt == 50 || briefSt == 55 || briefSt == 60 || briefSt == 80 || briefSt == 95
				EvaluateAct3Materials(briefSt, True, True)
			Else
				PlayAct3StageBriefing(briefSt)
				If briefSt == 70 && !AreStageBuildingsComplete(70) && !HasMaterialsForAct3Stage(70)
					ActivateAct3SupplyMission(70, True, False, True)
				EndIf
			EndIf
			If st < 100
				CheckOutpostPowerHealth(andRef, True)
			EndIf
			Return
		EndIf
		If st < 100
			CheckOutpostPowerHealth(andRef, True)
		EndIf
		If st == 95 && CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			AdvanceToStage(100)
			Return
		EndIf
		If (st == 50 || st == 55 || st == 60 || st == 80 || st == 95) && !bWaitingSupply
			ScheduleReactiveShortageCheck(0.8)
		EndIf
	ElseIf akSource == Alias_PartnerOutpost
		If st == 70
			CheckInterSystemCargoLinkState()
			If GetStage() == 70 && !bWaitingSupply && !AreStageBuildingsComplete(70) && !HasMaterialsForAct3Stage(70)
				ScheduleReactiveShortageCheck(0.8)
			EndIf
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopObjectPlaced(ReferenceAlias akSource, ObjectReference akReference)
	If !akReference
		Return
	EndIf
	CancelTimer(TimerShortageCheck)
	Int st = GetStage()
	If akSource == Alias_PartnerOutpost
		If st == 70 && (IsInterCargoLinkRef(akReference) || AreStageBuildingsComplete(70))
			ClearAct3SupplyMission()
			SetObjectiveDisplayed(70, True, True)
			Self.SetActive(True)
			CheckInterSystemCargoLinkState()
		ElseIf st == 70 && bWaitingSupply
			If HasMaterialsForAct3Stage(70)
				CheckAct3SupplyResolved()
			Else
				RefreshSupplySubObjectives(70, True)
			EndIf
		EndIf
		Return
	EndIf
	If akSource != Alias_AndraphonOutpost
		Return
	EndIf
	ObjectReference andRef = akSource.GetRef()
	If IsHe3HarvesterRef(akReference)
		bHasHe3Extractor = True
	EndIf
	If IsPowerRef(akReference)
		bHasPower = True
	EndIf
	If IsGasStorageRef(akReference)
		bHasGasStorage = True
	EndIf
	If IsInterCargoLinkRef(akReference)
		bHasInterCargoLink = True
	EndIf
	If IsCrewStationRef(akReference)
		bHasCrewStation = True
	EndIf
	SyncAndraphonBuildFlags(andRef)
	If IsPowerRef(akReference) && bPowerAlertActive
		CheckOutpostPowerHealth(andRef, False)
	EndIf

	If st == 50 && bHasHe3Extractor
		AdvanceToStage(55)
		Return
	ElseIf st == 55 && bHasGasStorage && bLinkedHe3ToGas
		AdvanceToStage(60)
		Return
	ElseIf st == 60 && bHasInterCargoLink
		AdvanceToStage(65)
		Return
	ElseIf st == 80 && bHasCrewStation
		AdvanceToStage(85)
		Return
	ElseIf st == 95
		If CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost(andRef)
			If bInWorkshopMode
				PendingPostWorkshopBriefStage = 100
			Else
				AdvanceToStage(100)
			EndIf
			Return
		ElseIf CountTurretsAtOutpost(andRef, False) >= 2 && CountTurretsAtOutpost(andRef, True) < 2
			CheckOutpostPowerHealth(andRef, !bInWorkshopMode)
		EndIf
	EndIf

	If (st == 50 || st == 55 || st == 60 || st == 80 || st == 95) && bWaitingSupply
		If AreStageBuildingsComplete(st)
			ClearAct3SupplyMission()
			SetObjectiveDisplayed(st, True, True)
			Self.SetActive(True)
		ElseIf HasMaterialsForAct3Stage(st)
			CheckAct3SupplyResolved()
		Else
			RefreshSupplySubObjectives(st, True)
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopObjectRemoved(ReferenceAlias akSource, ObjectReference akReference)
	If akSource == Alias_AndraphonOutpost
		Int st = GetStage()
		SyncAndraphonBuildFlags(akSource.GetRef())
		If (st == 50 || st == 55 || st == 60 || st == 80 || st == 95) && !bInWorkshopMode && !bWaitingSupply
			ScheduleReactiveShortageCheck(1.0)
		EndIf
	ElseIf akSource == Alias_PartnerOutpost
		Int stP = GetStage()
		If stP == 70 && !bInWorkshopMode && !bWaitingSupply
			ScheduleReactiveShortageCheck(1.0)
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnOutpostItemPowerOff(ReferenceAlias akSource, ObjectReference akPoweredItem)
	If akSource == Alias_AndraphonOutpost
		CheckOutpostPowerHealth(akSource.GetRef(), !bInWorkshopMode)
	EndIf
EndEvent

Event ReferenceAlias.OnOutpostItemPowerOn(ReferenceAlias akSource, ObjectReference akPoweredItem, ObjectReference akPowerGenerator)
	If akSource == Alias_AndraphonOutpost
		If bPowerAlertActive
			CheckOutpostPowerHealth(akSource.GetRef(), False)
		EndIf
		If GetStage() == 95 && CountTurretsAtOutpost(akSource.GetRef(), True) >= 2 && HasSecurityMiniBotAtOutpost(akSource.GetRef())
			If bInWorkshopMode
				PendingPostWorkshopBriefStage = 100
			Else
				AdvanceToStage(100)
			EndIf
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopOutputLink(ReferenceAlias akSourceAlias, ObjectReference akSource, ObjectReference akTarget)
	If akSourceAlias != Alias_AndraphonOutpost
		Return
	EndIf
	Int st = GetStage()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	SyncAndraphonBuildFlags(andRef)
	If st == 55
		If (IsGasStorageRef(akTarget) || bHasGasStorage) && (IsHe3HarvesterRef(akSource) || bHasHe3Extractor)
			bHasGasStorage = True
			bLinkedHe3ToGas = True
			AdvanceToStage(60)
			Return
		EndIf
	ElseIf st == 65
		If (IsGasStorageRef(akSource) || IsHe3HarvesterRef(akSource)) && akTarget && !IsGasStorageRef(akTarget) && !IsOutpostBeaconRef(akTarget)
			bLinkedFuelHe3 = True
			AdvanceToStage(70)
			Return
		EndIf
	EndIf
EndEvent

Event SQ_OutpostCargoLinkScript.SQ_OutpostCargoLinkChanged(SQ_OutpostCargoLinkScript akSender, Var[] akArgs)
	If GetStage() == 70 && akArgs && akArgs.Length >= 4
		ObjectReference newTarget = akArgs[3] as ObjectReference
		If newTarget
			AdvanceToStage(80)
		EndIf
	EndIf
EndEvent

Event Actor.OnPlayerCompleteResearch(Actor akSender, ObjectReference akBench, Location akLocation, ResearchProject akProject)
	If GetStage() == 90 && IsDefense1Researched()
		EvaluateDefenseResearchGate(True)
	EndIf
EndEvent

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer, int aiTransferReason)
	If bWaitingSupply
		CheckAct3SupplyResolved()
	EndIf
EndEvent

Event ObjectReference.OnItemRemoved(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer, int aiTransferReason)
	If !bInWorkshopMode && !bWaitingSupply && !bWaitingResearch && !bAdvancingStage && IsTrackedAct3Resource(akBaseItem)
		ScheduleReactiveShortageCheck(1.2)
	EndIf
EndEvent

Event ReferenceAlias.OnDeath(ReferenceAlias akSender, ObjectReference akKiller)
	If GetStage() == 100
		CheckRaidCompletion()
	EndIf
EndEvent

Event OnTimer(Int aiTimerID)
	If aiTimerID == TimerSupplyPoll && bWaitingSupply
		CheckAct3SupplyResolved()
		If bWaitingSupply
			StartTimer(2.0, TimerSupplyPoll)
		EndIf
	ElseIf aiTimerID == TimerShortageCheck
		CheckReactiveAct3Shortage()
	ElseIf aiTimerID == TimerCargoLinkPoll && GetStage() == 70
		CheckInterSystemCargoLinkState()
		If GetStage() == 70
			StartTimer(2.5, TimerCargoLinkPoll)
		EndIf
	ElseIf aiTimerID == TimerCrewPoll && GetStage() == 85
		CheckCrewAssignedState(True)
		If GetStage() == 85
			StartTimer(2.5, TimerCrewPoll)
		EndIf
	ElseIf aiTimerID == TimerResearchPoll && GetStage() == 90
		EvaluateDefenseResearchGate(False)
		If GetStage() == 90 && (bWaitingSkillRank2 || bWaitingResearch)
			StartTimer(2.5, TimerResearchPoll)
		EndIf
	ElseIf aiTimerID == TimerRaidPoll && GetStage() == 100
		CheckRaidCompletion()
		If GetStage() == 100
			StartTimer(3.0, TimerRaidPoll)
		EndIf
	ElseIf aiTimerID == TimerLocationPoll
		Int stLoc = GetStage()
		If (stLoc == 20 || stLoc == 30) && !bWaitingShipPrep
			CheckLocationProgression()
			Int stAfter = GetStage()
			If (stAfter == 20 || stAfter == 30) && !bWaitingShipPrep
				StartTimer(2.0, TimerLocationPoll)
			EndIf
		EndIf
	ElseIf aiTimerID == TimerVascoVoiceEscort
		Actor vEsc = GetVascoActor()
		Actor pEsc = Game.GetPlayer()
		If !vEsc || !pEsc || !vEsc.IsTalking()
			If vEsc
				vEsc.SetRestrained(False)
				vEsc.ClearLookAt()
				vEsc.EvaluatePackage()
			EndIf
		Else
			If vEsc.IsInCombat() || IsPlayerInSpaceNow() || pEsc.IsInInterior() || bInWorkshopMode
				vEsc.SetRestrained(False)
			ElseIf !Utility.IsGameMenuPaused()
				Float dEsc = vEsc.GetDistance(pEsc)
				If dEsc >= 0.0 && dEsc <= 8.0 && vEsc.GetParentCell() == pEsc.GetParentCell()
					vEsc.SetRestrained(True)
					vEsc.SetLookAt(pEsc)
				ElseIf dEsc > 8.5 || dEsc < 0.0 || vEsc.GetParentCell() != pEsc.GetParentCell()
					vEsc.SetRestrained(False)
					vEsc.SetLookAt(pEsc)
					vEsc.EvaluatePackage()
				EndIf
			EndIf
			StartTimer(0.6, TimerVascoVoiceEscort)
		EndIf
	EndIf
EndEvent

; ============================================================================
; Transceptor de Constelacion (Capa 03 — cierre en 1 clic con "Cerrar")
; ============================================================================
Function ReplayAct3StepVoice()
	If bReplayBusy || bIntroBusy
		Return
	EndIf
	If bWaitingShipPrep
		ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
		If shipCtrl && shipCtrl.IsShipSubbranchActive()
			shipCtrl.ReplayShipStepVoice()
			Return
		EndIf
	EndIf
	If GetStage() == 90
		ElSecretoDeVasco_Rank2Controller rank2Rep = GetRank2Controller()
		If rank2Rep && rank2Rep.IsRank2SubbranchActive()
			rank2Rep.ReplayRank2StepVoice()
			Return
		EndIf
	EndIf
	bReplayBusy = True
	BringVascoCloseToPlayer(6.0)
	Utility.Wait(0.25)
	Int st = GetStage()
	If st == 20 || st == 30
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E02), True)
	ElseIf st == 40
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E03), True)
	ElseIf st == 50
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E04), True)
	ElseIf st == 55
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E05), True)
	ElseIf st == 60
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E06), True)
	ElseIf st == 65
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E07), True)
	ElseIf st == 70
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E08), True)
	ElseIf st == 80
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E09), True)
	ElseIf st == 85
		If bWaitingCrewRecruit
			If bCrewHiredPhase
				SpeakLine(GetVascoActor(), GetAct3Topic(0x00000F21), True)
			Else
				SpeakLine(GetVascoActor(), GetAct3Topic(0x00000F20), True)
			EndIf
		Else
			SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0A), True)
		EndIf
	ElseIf st == 90
		If !HasOutpostEngRank2()
			SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0B), True)
		Else
			SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0C), True)
		EndIf
	ElseIf st == 95
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0D), True)
	ElseIf st == 100
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E0E), True)
	Else
		SpeakLine(GetVascoActor(), GetAct3Topic(0x00000E11), True)
	EndIf
	bReplayBusy = False
EndFunction

Function ShowAct3StepDetail()
	Int st = GetStage()
	Int msgId = 0x00000D08
	If st == 30
		msgId = 0x00000D09
	ElseIf st == 40
		msgId = 0x00000D0A
	ElseIf st == 50
		msgId = 0x00000D0B
	ElseIf st == 55
		msgId = 0x00000D0C
	ElseIf st == 60
		msgId = 0x00000D0D
	ElseIf st == 65
		msgId = 0x00000D0E
	ElseIf st == 70
		msgId = 0x00000D0F
	ElseIf st == 80
		msgId = 0x00000D10
	ElseIf st == 85
		msgId = 0x00000D11
	ElseIf st == 90
		msgId = 0x00000D12
	ElseIf st == 95
		msgId = 0x00000D13
	ElseIf st == 100
		msgId = 0x00000D14
	ElseIf st == 110
		msgId = 0x00000D15
	ElseIf st >= 120
		msgId = 0x00000D16
	EndIf
	Message m = GetAct3Message(msgId)
	If m && m.Show() == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Function ShowAct3SupplyCounts()
	ResolveRuntimeForms()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	Int btn = MsgAct3SupplyCheck.Show( \
		GetTotalCount(ResIron, andRef) as Float, \
		GetTotalCount(ResAluminum, andRef) as Float, \
		GetTotalCount(ResNickel, andRef) as Float, \
		GetTotalCount(ResCopper, andRef) as Float, \
		GetTotalCount(ResTitanium, andRef) as Float, \
		GetTotalCount(ResCommRelay, andRef) as Float, \
		GetTotalCount(ResReactiveGauge, andRef) as Float, \
		GetTotalCount(ResPositronBattery, andRef) as Float, \
		GetTotalCount(ResZeroWire, andRef) as Float \
	)
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Bool Function OpenMaterialLookupSubmenu()
	bCloseTransceiverNow = False
	Message menuMsg = Game.GetFormFromFile(0x00000A45, "ElSecretoDeVasco.esm") as Message
	Message guideFeAl = Game.GetFormFromFile(0x00000A46, "ElSecretoDeVasco.esm") as Message
	Message guideMfg = Game.GetFormFromFile(0x00000A47, "ElSecretoDeVasco.esm") as Message
	Message guideMetals = Game.GetFormFromFile(0x00000A48, "ElSecretoDeVasco.esm") as Message
	Message guideRare = Game.GetFormFromFile(0x00000A49, "ElSecretoDeVasco.esm") as Message
	Message guideAdv = GetAct3Message(0x00000D25)

	Topic topFeAl = Game.GetFormFromFile(0x00000A63, "ElSecretoDeVasco.esm") as Topic
	Topic topMfg = Game.GetFormFromFile(0x00000A64, "ElSecretoDeVasco.esm") as Topic
	Topic topMetals = Game.GetFormFromFile(0x00000A65, "ElSecretoDeVasco.esm") as Topic
	Topic topRare = Game.GetFormFromFile(0x00000A66, "ElSecretoDeVasco.esm") as Topic
	Topic topAdv = GetAct3Topic(0x00000E13)

	If guideAdv
		Int gA = guideAdv.Show()
		If gA == 0 && topAdv
			PendingMatVoiceTopic = topAdv
			Return True
		ElseIf gA == 1
			bCloseTransceiverNow = True
			Return False
		EndIf
	EndIf

	If !menuMsg
		Return False
	EndIf
	Bool bSub = True
	While bSub
		Int mbtn = menuMsg.Show()
		If mbtn == 0 && guideFeAl
			Int g0 = guideFeAl.Show()
			If g0 == 0 && topFeAl
				PendingMatVoiceTopic = topFeAl
				Return True
			ElseIf g0 == 1
				bCloseTransceiverNow = True
				Return False
			EndIf
		ElseIf mbtn == 1 && guideMfg
			Int g1 = guideMfg.Show()
			If g1 == 0 && topMfg
				PendingMatVoiceTopic = topMfg
				Return True
			ElseIf g1 == 1
				bCloseTransceiverNow = True
				Return False
			EndIf
		ElseIf mbtn == 2 && guideMetals
			Int g2 = guideMetals.Show()
			If g2 == 0 && topMetals
				PendingMatVoiceTopic = topMetals
				Return True
			ElseIf g2 == 1
				bCloseTransceiverNow = True
				Return False
			EndIf
		ElseIf mbtn == 3 && guideRare
			Int g3 = guideRare.Show()
			If g3 == 0 && topRare
				PendingMatVoiceTopic = topRare
				Return True
			ElseIf g3 == 1
				bCloseTransceiverNow = True
				Return False
			EndIf
		Else
			If mbtn == 5
				bCloseTransceiverNow = True
			EndIf
			bSub = False
		EndIf
	EndWhile
	Return False
EndFunction

Function PlayPendingMaterialVoice()
	Topic t = PendingMatVoiceTopic
	PendingMatVoiceTopic = None
	If !t || bReplayBusy || bIntroBusy
		Return
	EndIf
	bReplayBusy = True
	BringVascoCloseToPlayer(6.0)
	Utility.Wait(0.25)
	SpeakLine(GetVascoActor(), t, True)
	bReplayBusy = False
EndFunction

Function OpenAct3RecipesSubmenu()
	Message r0 = GetAct3Message(0x00000D04)
	Message r1 = GetAct3Message(0x00000D05)
	Message r2 = GetAct3Message(0x00000D06)
	Message r3 = GetAct3Message(0x00000D07)
	Bool bSub = True
	While bSub
		Int btn = MsgAct3RecipeMenu.Show()
		Int leaf = 1
		If btn == 0 && r0
			leaf = r0.Show()
		ElseIf btn == 1 && r1
			leaf = r1.Show()
		ElseIf btn == 2 && r2
			leaf = r2.Show()
		ElseIf btn == 3 && r3
			leaf = r3.Show()
		Else
			If btn == 5
				bCloseTransceiverNow = True
			EndIf
			bSub = False
		EndIf
		If bSub && leaf == 0
			bCloseTransceiverNow = True
			bSub = False
		EndIf
	EndWhile
EndFunction

Function OpenCrewTransceiverSubmenu()
	Message subMsg = GetAct3Message(0x00000F03)
	Message mRoster = GetAct3Message(0x00000F01)
	Message mHow = GetAct3Message(0x00000F02)
	Message mCounts = GetAct3Message(0x00000F04)
	If !subMsg
		Message mcFallback = GetAct3Message(0x00000D1F)
		If mcFallback && mcFallback.Show() == 0
			bCloseTransceiverNow = True
		EndIf
		Return
	EndIf
	Bool bSub = True
	While bSub
		Int btn = subMsg.Show()
		Int leaf = 1
		If btn == 0 && mRoster
			leaf = mRoster.Show()
		ElseIf btn == 1 && mHow
			leaf = mHow.Show()
		ElseIf btn == 2 && mCounts
			leaf = mCounts.Show(GetNonVascoRecruitedCrewCount() as Float, GetShipAssignedCrewCount() as Float, GetAssignedCrewAtAndraphonCount() as Float)
		Else
			If btn == 3
				bCloseTransceiverNow = True
			EndIf
			bSub = False
		EndIf
		If bSub && leaf == 0
			bCloseTransceiverNow = True
			bSub = False
		EndIf
	EndWhile
EndFunction

Form[] Function GetAct3ResourceFormArray()
	ResolveRuntimeForms()
	Form[] res = new Form[14]
	res[0] = ResAluminum
	res[1] = ResIron
	res[2] = ResNickel
	res[3] = ResCopper
	res[4] = ResTitanium
	res[5] = ResTungsten
	res[6] = ResBeryllium
	res[7] = ResLead
	res[8] = ResFluorine
	res[9] = ResAdaptiveFrame
	res[10] = ResZeroWire
	res[11] = ResCommRelay
	res[12] = ResReactiveGauge
	res[13] = ResPositronBattery
	Return res
EndFunction

Bool Function IsTacticalSupplyRewardUnlocked()
	Return GetStage() >= 120 || bAct3RewardGranted || IsCompleted()
EndFunction

Form[] Function GetRadioTacticalFormArray()
	If RadioTacticalForms && RadioTacticalForms.Length == 31
		Return RadioTacticalForms
	EndIf
	RadioTacticalForms = new Form[31]
	; Curacion y curas de afecciones (9)
	RadioTacticalForms[0] = Game.GetFormFromFile(0x0000ABF9, "Starfield.esm") ; Aid_MedPack
	RadioTacticalForms[1] = Game.GetFormFromFile(0x0029A847, "Starfield.esm") ; Aid_TraumaPack
	RadioTacticalForms[2] = Game.GetFormFromFile(0x002A9DE8, "Starfield.esm") ; Aid_EmergencyKit
	RadioTacticalForms[3] = Game.GetFormFromFile(0x0029A859, "Starfield.esm") ; Aid_Craft_Panacea
	RadioTacticalForms[4] = Game.GetFormFromFile(0x002F4459, "Starfield.esm") ; Aid_Affl_Bandages_01
	RadioTacticalForms[5] = Game.GetFormFromFile(0x002F4436, "Starfield.esm") ; Aid_Affl_Antibiotics_01
	RadioTacticalForms[6] = Game.GetFormFromFile(0x002F445C, "Starfield.esm") ; Aid_Affl_HealPaste_01
	RadioTacticalForms[7] = Game.GetFormFromFile(0x002F445A, "Starfield.esm") ; Aid_Affl_Injector_01
	RadioTacticalForms[8] = Game.GetFormFromFile(0x002F445B, "Starfield.esm") ; Aid_Affl_Immobilizer_01
	; Municion activa jugable (22 calibres)
	RadioTacticalForms[9] = Game.GetFormFromFile(0x0004AD3E, "Starfield.esm")  ; Ammo777mm
	RadioTacticalForms[10] = Game.GetFormFromFile(0x002B5590, "Starfield.esm") ; Ammo65mm
	RadioTacticalForms[11] = Game.GetFormFromFile(0x002B558D, "Starfield.esm") ; Ammo762mm
	RadioTacticalForms[12] = Game.GetFormFromFile(0x002B5595, "Starfield.esm") ; Ammo11mm
	RadioTacticalForms[13] = Game.GetFormFromFile(0x002B559B, "Starfield.esm") ; Ammo9x39mm
	RadioTacticalForms[14] = Game.GetFormFromFile(0x002B559C, "Starfield.esm") ; Ammo27Caliber
	RadioTacticalForms[15] = Game.GetFormFromFile(0x002B5598, "Starfield.esm") ; Ammo45Caliber
	RadioTacticalForms[16] = Game.GetFormFromFile(0x002B5599, "Starfield.esm") ; Ammo43Ultramag
	RadioTacticalForms[17] = Game.GetFormFromFile(0x002B5597, "Starfield.esm") ; Ammo50Caliber
	RadioTacticalForms[18] = Game.GetFormFromFile(0x002B558E, "Starfield.esm") ; Ammo75mmWhitehot
	RadioTacticalForms[19] = Game.GetFormFromFile(0x002B558F, "Starfield.esm") ; AmmoMIArray65
	RadioTacticalForms[20] = Game.GetFormFromFile(0x002B559A, "Starfield.esm") ; AmmoMIArray43
	RadioTacticalForms[21] = Game.GetFormFromFile(0x002B5596, "Starfield.esm") ; AmmoMIArray50
	RadioTacticalForms[22] = Game.GetFormFromFile(0x0000E8EC, "Starfield.esm") ; AmmoLaser (3KV LZR)
	RadioTacticalForms[23] = Game.GetFormFromFile(0x002BAE3F, "Starfield.esm") ; AmmoLaserSmall (1.5KV LZR)
	RadioTacticalForms[24] = Game.GetFormFromFile(0x002B558A, "Starfield.esm") ; AmmoParticleFuseLight
	RadioTacticalForms[25] = Game.GetFormFromFile(0x002B558B, "Starfield.esm") ; AmmoParticleFuseHeavy
	RadioTacticalForms[26] = Game.GetFormFromFile(0x000547A1, "Starfield.esm") ; AmmoShotgun (12G)
	RadioTacticalForms[27] = Game.GetFormFromFile(0x002B4AFB, "Starfield.esm") ; AmmoShotshell (Caseless)
	RadioTacticalForms[28] = Game.GetFormFromFile(0x002B4AFC, "Starfield.esm") ; AmmoShotshellCLL (15x25 CLL)
	RadioTacticalForms[29] = Game.GetFormFromFile(0x002B5594, "Starfield.esm") ; AmmoRivet (12.5mm ST)
	RadioTacticalForms[30] = Game.GetFormFromFile(0x002B5592, "Starfield.esm") ; Ammo40mmXPL
	Return RadioTacticalForms
EndFunction

Form[] Function GetRadioStoreFormArray()
	ResolveRuntimeForms()
	Bool bTactical = IsTacticalSupplyRewardUnlocked()
	Int totalLen = 15
	If bTactical
		totalLen = 46
	EndIf
	Form[] items = new Form[totalLen]
	items[0] = ResAluminum
	items[1] = ResIron
	items[2] = ResNickel
	items[3] = ResCopper
	items[4] = ResTitanium
	items[5] = ResTungsten
	items[6] = ResBeryllium
	items[7] = ResLead
	items[8] = ResFluorine
	items[9] = ResAdaptiveFrame
	items[10] = ResZeroWire
	items[11] = ResCommRelay
	items[12] = ResReactiveGauge
	items[13] = ResPositronBattery
	items[14] = FormShipRepairKit
	If bTactical
		Form[] tac = GetRadioTacticalFormArray()
		Int j = 0
		While j < 31
			items[15 + j] = tac[j]
			j += 1
		EndWhile
	EndIf
	Return items
EndFunction

Function FillTacticalDailyStock(Int[] aiStock)
	If !aiStock || aiStock.Length < 46
		Return
	EndIf
	; Curacion (15..23)
	aiStock[15] = 10
	aiStock[16] = 6
	aiStock[17] = 4
	aiStock[18] = 2
	aiStock[19] = 4
	aiStock[20] = 4
	aiStock[21] = 4
	aiStock[22] = 4
	aiStock[23] = 4
	; Municion (24..45)
	aiStock[24] = 250
	aiStock[25] = 200
	aiStock[26] = 200
	aiStock[27] = 180
	aiStock[28] = 150
	aiStock[29] = 150
	aiStock[30] = 150
	aiStock[31] = 120
	aiStock[32] = 100
	aiStock[33] = 120
	aiStock[34] = 180
	aiStock[35] = 160
	aiStock[36] = 160
	aiStock[37] = 180
	aiStock[38] = 150
	aiStock[39] = 120
	aiStock[40] = 100
	aiStock[41] = 100
	aiStock[42] = 100
	aiStock[43] = 80
	aiStock[44] = 80
	aiStock[45] = 30
EndFunction

Function RefreshDailyVendorCycleIfNeeded()
	Float nowDay = Utility.GetCurrentGameTime()
	Bool bTactical = IsTacticalSupplyRewardUnlocked()
	Int expectedLen = 15
	If bTactical
		expectedLen = 46
	EndIf
	If LastVendorRestockDay < 0.0 || (nowDay - LastVendorRestockDay) >= 1.0 || !VendorDailyStock || VendorDailyStock.Length < 15
		LastVendorRestockDay = nowDay
		VendorDailyCreditsLeft = 11000
		VendorDailyStock = new Int[expectedLen]
		VendorDailyStock[0] = 40
		VendorDailyStock[1] = 40
		VendorDailyStock[2] = 30
		VendorDailyStock[3] = 30
		VendorDailyStock[4] = 25
		VendorDailyStock[5] = 25
		VendorDailyStock[6] = 25
		VendorDailyStock[7] = 25
		VendorDailyStock[8] = 25
		VendorDailyStock[9] = 15
		VendorDailyStock[10] = 15
		VendorDailyStock[11] = 8
		VendorDailyStock[12] = 12
		VendorDailyStock[13] = 8
		VendorDailyStock[14] = 6
		If bTactical
			FillTacticalDailyStock(VendorDailyStock)
		EndIf
	ElseIf bTactical && VendorDailyStock.Length < 46
		Int[] expanded = new Int[46]
		Int k = 0
		While k < 15
			expanded[k] = VendorDailyStock[k]
			k += 1
		EndWhile
		FillTacticalDailyStock(expanded)
		VendorDailyStock = expanded
	EndIf
EndFunction

Function OpenRadioBarterStore(Bool abSellOnly = False)
	ResolveRuntimeForms()
	RefreshDailyVendorCycleIfNeeded()
	Actor p = Game.GetPlayer()
	If !p || !FormRadioVendorBase || !FormRadioVendorCont || !KwVendorContainer01
		Return
	EndIf

	Actor v = p.PlaceActorAtMe(FormRadioVendorBase, 4, None, False, True, False)
	ObjectReference c = p.PlaceAtMe(FormRadioVendorCont, 1, False, True, False)
	If !v || !c
		If c
			c.Delete()
		EndIf
		If v
			v.Delete()
		EndIf
		Return
	EndIf

	v.RemoveAllItems()
	c.RemoveAllItems()
	If FormRadioVendorFactKiosk
		v.RemoveFromFaction(FormRadioVendorFactKiosk)
	EndIf
	If FormRadioVendorFactTrade
		v.AddToFaction(FormRadioVendorFactTrade)
		c.SetFactionOwner(FormRadioVendorFactTrade)
	EndIf

	If ItemCredits && VendorDailyCreditsLeft > 0
		c.AddItem(ItemCredits, VendorDailyCreditsLeft, True)
	EndIf
	Form[] stockForms = GetRadioStoreFormArray()
	Int count = stockForms.Length
	If VendorDailyStock.Length < count
		count = VendorDailyStock.Length
	EndIf
	Int i = 0
	If !abSellOnly
		While i < count
			If stockForms[i] && VendorDailyStock[i] > 0
				c.AddItem(stockForms[i], VendorDailyStock[i], True)
			EndIf
			i += 1
		EndWhile
	EndIf

	v.SetLinkedRef(c, KwVendorContainer01)
	Utility.Wait(0.25)
	v.ShowBarterMenu()

	If ItemCredits
		VendorDailyCreditsLeft = c.GetItemCount(ItemCredits)
	EndIf
	If !abSellOnly
		i = 0
		While i < count
			If stockForms[i]
				VendorDailyStock[i] = c.GetItemCount(stockForms[i])
			EndIf
			i += 1
		EndWhile
	EndIf

	Utility.Wait(0.1)
	If c
		c.Delete()
	EndIf
	If v
		v.Delete()
	EndIf

	If bWaitingSupply
		CheckAct3SupplyResolved()
	EndIf
EndFunction

Bool Function OrderMissingStageMaterialsByRadio(Int aiStage = 0)
	ResolveRuntimeForms()
	Actor p = Game.GetPlayer()
	If !p || !ItemCredits
		Return False
	EndIf
	Int st = aiStage
	If st <= 0
		If PausedSupplyStage > 0
			st = PausedSupplyStage
		Else
			st = GetStage()
		EndIf
	EndIf
	If st != 50 && st != 55 && st != 60 && st != 70 && st != 80 && st != 90 && st != 95
		Message mNo0 = GetAct3Message(0x00000F74)
		If mNo0
			mNo0.Show()
		EndIf
		Return False
	EndIf

	ObjectReference activeOut = GetActiveOutpostForStage(st)
	Int[] req = GetAct3RemainingRequirements(st)
	Form[] resForms = GetAct3ResourceFormArray()
	Int[] defCounts = new Int[14]
	Int totalUnits = 0
	Float rawCost = 0.0
	Int i = 0
	While i < 14
		If req[i] > 0 && resForms[i]
			Int have = GetTotalCount(resForms[i], activeOut)
			Int need = CalcDeficit(req[i], have)
			If need > 0
				defCounts[i] = need
				totalUnits += need
				Int unitVal = resForms[i].GetGoldValue()
				If i <= 8 && unitVal < 12
					unitVal = 12
				ElseIf i >= 9 && unitVal < 55
					unitVal = 55
				EndIf
				rawCost += (unitVal * need) as Float
			EndIf
		EndIf
		i += 1
	EndWhile

	If totalUnits <= 0
		Message mNone = GetAct3Message(0x00000F74)
		If mNone
			mNone.Show()
		EndIf
		Return False
	EndIf

	Int totalCost = Math.Ceiling(rawCost * 1.20)
	If totalCost < totalUnits
		totalCost = totalUnits
	EndIf
	Int playerCreds = p.GetItemCount(ItemCredits)

	Message mConf = GetAct3Message(0x00000F71)
	If !mConf || mConf.Show(totalUnits as Float, totalCost as Float, playerCreds as Float) != 0
		Return False
	EndIf

	If playerCreds < totalCost
		Message mNoCreds = GetAct3Message(0x00000F73)
		If mNoCreds
			mNoCreds.Show(totalCost as Float, playerCreds as Float)
		EndIf
		Return False
	EndIf

	p.RemoveItem(ItemCredits, totalCost, True)
	ObjectReference destRef = Game.GetPlayerHomeSpaceShip()
	If !destRef
		destRef = p
	EndIf
	i = 0
	While i < 14
		If defCounts[i] > 0 && resForms[i]
			destRef.AddItem(resForms[i], defCounts[i], True)
		EndIf
		i += 1
	EndWhile

	CancelTimer(TimerSupplyPoll)
	Message mOk = GetAct3Message(0x00000F72)
	If mOk
		mOk.Show(totalCost as Float, totalUnits as Float)
	EndIf

	If bWaitingSupply
		CheckAct3SupplyResolved()
	Else
		EvaluateAct3Materials(st, False, True)
	EndIf
	Return True
EndFunction

Function OpenRadioLogisticsSubmenu()
	If bWaitingShipPrep
		ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
		If shipCtrl && shipCtrl.GetStage() < 30
			Message mUnav = GetAct3Message(0x00000F75)
			If mUnav
				mUnav.Show()
			EndIf
			Return
		EndIf
	EndIf
	If IsTacticalSupplyRewardUnlocked()
		Message mTradeUnlocked = GetAct3Message(0x00000F76)
		If !mTradeUnlocked
			mTradeUnlocked = GetAct3Message(0x00000F70)
		EndIf
		If !mTradeUnlocked
			Return
		EndIf
		Bool bSubU = True
		While bSubU
			RefreshDailyVendorCycleIfNeeded()
			Int btnU = mTradeUnlocked.Show(VendorDailyCreditsLeft as Float)
			If btnU == 0
				bCloseTransceiverNow = True
				bSubU = False
				OpenRadioBarterStore(False)
			ElseIf btnU == 1
				bCloseTransceiverNow = True
				bSubU = False
				OpenRadioBarterStore(True)
			ElseIf btnU == 2
				bSubU = False
			Else
				bCloseTransceiverNow = True
				bSubU = False
			EndIf
		EndWhile
		Return
	EndIf
	Message mTrade = GetAct3Message(0x00000F70)
	If !mTrade
		Return
	EndIf
	Bool bSub = True
	While bSub
		RefreshDailyVendorCycleIfNeeded()
		Int btn = mTrade.Show(VendorDailyCreditsLeft as Float)
		If btn == 0
			OrderMissingStageMaterialsByRadio(0)
			bCloseTransceiverNow = True
			bSub = False
		ElseIf btn == 1
			bCloseTransceiverNow = True
			bSub = False
			OpenRadioBarterStore(False)
		ElseIf btn == 2
			bCloseTransceiverNow = True
			bSub = False
			OpenRadioBarterStore(True)
		ElseIf btn == 3
			bSub = False
		Else
			bCloseTransceiverNow = True
			bSub = False
		EndIf
	EndWhile
EndFunction

Function OpenAct3TransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	If bWaitingShipPrep
		ElSecretoDeVasco_ShipController shipCtrl = GetShipController()
		If shipCtrl && shipCtrl.IsShipSubbranchActive()
			shipCtrl.OpenShipTransceiverMenu()
			Return
		EndIf
	EndIf
	If GetStage() == 90
		ElSecretoDeVasco_Rank2Controller rank2Menu = GetRank2Controller()
		If rank2Menu && rank2Menu.IsRank2SubbranchActive()
			rank2Menu.OpenRank2TransceiverMenu()
			Return
		EndIf
	EndIf
	bMenuBusy = True
	bCloseTransceiverNow = False

	Bool bLoop = True
	While bLoop
		Int btn = MsgAct3TransceiverMenu.Show()
		If btn == 0
			ShowAct3StepDetail()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 1
			bLoop = False
			bMenuBusy = False
			ReplayAct3StepVoice()
			Return
		ElseIf btn == 2
			Int st = GetStage()
			If st == 65
				Message mf = GetAct3Message(0x00000D24)
				If mf && mf.Show() == 0
					bLoop = False
				EndIf
			ElseIf st == 85
				OpenCrewTransceiverSubmenu()
				If bCloseTransceiverNow
					bLoop = False
				EndIf
			ElseIf st == 90
				If !HasOutpostEngRank2()
					Message mSk = GetAct3Message(0x00000D1E)
					If mSk
						mSk.Show()
					EndIf
				ElseIf !HasMaterialsForAct3Stage(90)
					If ActivateAct3SupplyMission(90, True, False, False)
						bLoop = False
					EndIf
				Else
					ShowAct3SupplyCounts()
					If bCloseTransceiverNow
						bLoop = False
					EndIf
				EndIf
			ElseIf (st == 50 || st == 55 || st == 60 || st == 70 || st == 80 || st == 95) && !HasMaterialsForAct3Stage(st) && !AreStageBuildingsComplete(st)
				If ActivateAct3SupplyMission(st, True, False, True)
					bLoop = False
				EndIf
			Else
				ShowAct3SupplyCounts()
				If bCloseTransceiverNow
					bLoop = False
				EndIf
			EndIf
		ElseIf btn == 3
			OpenRadioLogisticsSubmenu()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 4
			If OpenMaterialLookupSubmenu()
				bLoop = False
				bMenuBusy = False
				PlayPendingMaterialVoice()
				Return
			ElseIf bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 5
			OpenAct3RecipesSubmenu()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 6
			Actor vasco = GetVascoActor()
			If vasco
				vasco.StopCombat()
			EndIf
			BringVascoCloseToPlayer(4.0)
			SyncVascoFollowAlias()
			MsgVascoCalled.Show()
			bLoop = False
		Else
			bLoop = False
		EndIf
	EndWhile

	bMenuBusy = False
EndFunction
