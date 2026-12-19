Scriptname ElSecretoDeVasco_QuestController extends Quest
{Controlador principal Acto I de El secreto de Vasco: puerta MQ101 1800, enlace exclusivo con Vasco, progresion imperativa de puestos, sub-misiones de recursos y recompensa Opción A.}

Int Property ModVersion = 1020 AutoReadOnly
Int CurrentVersion = 0

Group Aliases
	ReferenceAlias Property Alias_Vasco Auto Mandatory
	ReferenceAlias Property Alias_Outpost Auto Mandatory
	ReferenceAlias Property Alias_Amoli Auto Mandatory
	ReferenceAlias Property Alias_Wen Auto Mandatory
	ReferenceAlias Property Alias_LodgeBench Auto Mandatory
	ReferenceAlias Property Alias_PlayerShip Auto Mandatory
	ReferenceAlias Property Alias_VascoFollow Auto Mandatory
EndGroup

Group DirectRefs
	Actor Property AmoliRef Auto Mandatory
	Actor Property WenRef Auto Mandatory
	ObjectReference Property LodgeBenchRef Auto Mandatory
EndGroup

Group VanillaSystems
	Quest Property MQ101Quest Auto Mandatory
	Quest Property CrewVascoQuest Auto Mandatory
	Quest Property SQCompanions Auto Mandatory
	Quest Property SQCrew Auto Mandatory
	ActorValue Property AVLockedIn Auto Mandatory
	ActorValue Property AVCarryWeight Auto Mandatory
	ActorValue Property AVHarvesterRateMult Auto Mandatory
	GlobalVariable Property GlobLockedInCompanion Auto Mandatory
EndGroup

Group Items
	Form Property TransceiverItem Auto Mandatory
	MiscObject Property ItemCredits Auto Mandatory
	MiscObject Property ResLead Auto Mandatory
	MiscObject Property ResIron Auto Mandatory
	MiscObject Property ResAluminum Auto Mandatory
	MiscObject Property ResCopper Auto Mandatory
	MiscObject Property ResBeryllium Auto Mandatory
	MiscObject Property ResTungsten Auto Mandatory
	MiscObject Property ResSealant Auto Mandatory
	MiscObject Property ResAdaptiveFrame Auto Mandatory
EndGroup

Group Locations
	Location Property LocJemisonPlanet Auto Mandatory
	Location Property LocJemisonSurface Auto Mandatory
	Location Property LocJemisonOrbit Auto Mandatory
	Location Property LocNewAtlantis Auto Mandatory
EndGroup

Group Keywords
	Keyword Property KwdHarvesters Auto Mandatory
	Keyword Property KwdPower Auto Mandatory
	Keyword Property KwdStorage Auto Mandatory
	Keyword Property KwdStructures Auto Mandatory
	Keyword Property KwdCrafting Auto Mandatory
	Keyword Property KwdOutpostPreventPlacement Auto Mandatory
	Keyword Property KwdLocTypeSurface Auto Mandatory
	Keyword Property KwdLocTypeSettlement Auto Mandatory
EndGroup

Group VascoVoiceTopics
	Topic Property TopVascoIntro Auto Mandatory
	Topic Property TopVascoIntroB Auto Mandatory
	Topic Property TopVascoIntroC Auto Mandatory
	Topic Property TopVascoBloqueoOtro Auto Mandatory
	Topic Property TopVascoDespegar Auto Mandatory
	Topic Property TopVascoOrbita Auto Mandatory
	Topic Property TopVascoEscaneado Auto Mandatory
	Topic Property TopVascoAterrizado Auto Mandatory
	Topic Property TopVascoFaltaExt Auto Mandatory
	Topic Property TopVascoExtractor Auto Mandatory
	Topic Property TopVascoFaltaPow Auto Mandatory
	Topic Property TopVascoEnergia Auto Mandatory
	Topic Property TopVascoAlmacenOk Auto Mandatory
	Topic Property TopVascoAlmacenTipos Auto Mandatory
	Topic Property TopVascoAlmacenUbicacion Auto Mandatory
	Topic Property TopVascoFaltaMarcos Auto Mandatory
	Topic Property TopVascoTallerResumen Auto Mandatory
	Topic Property TopVascoTallerMarcos Auto Mandatory
	Topic Property TopVascoTallerPractica Auto Mandatory
	Topic Property TopVascoMatsOk Auto Mandatory
	Topic Property TopVascoAlmacenRegreso Auto Mandatory
	Topic Property TopVascoEnlace Auto Mandatory
	Topic Property TopVascoRefugio Auto Mandatory
	Topic Property TopVascoCompletado Auto Mandatory
	Topic Property TopVascoCompletadoB Auto Mandatory
EndGroup

Group PlayerVoiceTopics
	Topic Property TopPlayerAcepta Auto Mandatory
	Topic Property TopPlayerAterrizaje Auto Mandatory
	Topic Property TopPlayerFaltaExt Auto Mandatory
	Topic Property TopPlayerFaltaMarcos Auto Mandatory
	Topic Property TopPlayerCompletado Auto Mandatory
EndGroup

Group MenusAndMessages
	Message Property MsgVascoStartMenu Auto Mandatory
	Message Property MsgOtherCompanionLocked Auto Mandatory
	Message Property MsgTransceiverMenu Auto Mandatory
	Message Property MsgStep10Detail Auto Mandatory
	Message Property MsgStep20Detail Auto Mandatory
	Message Property MsgStep30Detail Auto Mandatory
	Message Property MsgStep35Detail Auto Mandatory
	Message Property MsgStep40Detail Auto Mandatory
	Message Property MsgStep50Detail Auto Mandatory
	Message Property MsgStep60Detail Auto Mandatory
	Message Property MsgStep70Detail Auto Mandatory
	Message Property MsgStep75Detail Auto Mandatory
	Message Property MsgStep80Detail Auto Mandatory
	Message Property MsgAct1Complete Auto Mandatory
	Message Property MsgSupplyCheck Auto Mandatory
	Message Property MsgRecipeMenu Auto Mandatory
	Message Property MsgRecipeMarcos Auto Mandatory
	Message Property MsgRecipeExtractor Auto Mandatory
	Message Property MsgRecipeEnergia Auto Mandatory
	Message Property MsgRecipeRefugio Auto Mandatory
	Message Property HelpFlycam Auto Mandatory
	Message Property HelpOutputLink Auto Mandatory
	Message Property MsgVascoCalled Auto Mandatory
	Message Property MsgVascoTallerMenu Auto Mandatory
	Message Property HelpTransceiverHotkey Auto Mandatory
EndGroup

Bool bWaitingSupply = False
Bool bHasStructure = False
Bool bHasCrafting = False
Bool bMenuBusy = False
Bool bCloseTransceiverNow = False
Bool bIntroBusy = False
Bool bAdvancingStage = False
Bool bExplainedLodgeWorkshop = False
Bool bWorkshopTalking = False
Bool bNeedsUpgradeRefresh = False
Bool bOutpostBriefingBusy = False
Bool bReplayBusy = False
Bool bSpeechBusy = False
Topic LastSpokenTopic = None
Float LastSpokenTime = 0.0
Bool bShowHotkeyTipOnUpgrade = False
Bool bReachedOrbit = False
Bool bAct1RewardGranted = False
Bool bLegacyCarryWeightMigrated = False
Bool bIdleChatterSilenced = False
Float SavedIdleChatterMin = 15.0
Float SavedIdleChatterMax = 30.0
Bool bVanillaDialogueTemp = False
Int PendingReturnBriefStage = 0
SpaceshipReference LastRegisteredShip = None
Topic PendingMatVoiceTopic = None

Int TimerSupplyPoll = 10
Int TimerMQ101Poll = 20
Int TimerReturnOutpostPoll = 30
Int TimerVascoVoiceEscort = 31

Form FormStorageSolidSm = None
Form FormStorageSolidMed = None
Form FormStorageSolidLarge = None
Form FormWorkbenchIndustrial = None
Form FormPackinDummy = None
Form FormAirlockSwitch02 = None
Form FormAirlockSwitch04 = None
Keyword KwdAnimFurnWorkbench = None
Keyword KwdAirlockGen = None
Keyword KwdAirlockInd = None
Keyword KwdKitInd = None
Keyword KwdKitMil = None
Keyword KwdKitSci = None
Keyword KwdKitHyd = None

Event OnInit()
	RegisterEvents()
	ApplyUpgradeIfNeeded()
	CheckMQ101AndSyncState()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	bVanillaDialogueTemp = False
	bMenuBusy = False
	bIntroBusy = False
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
	ApplyUpgradeIfNeeded()
	CheckMQ101AndSyncState()
EndEvent

Function ResolveUpgradedProperties()
	ObjectReference newBench = Game.GetFormFromFile(0x00110FB4, "Starfield.esm") as ObjectReference
	If newBench && LodgeBenchRef != newBench
		LodgeBenchRef = newBench
	EndIf
	If !TopVascoIntroB
		TopVascoIntroB = Game.GetFormFromFile(0x00000861, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoIntroC
		TopVascoIntroC = Game.GetFormFromFile(0x00000862, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoTallerResumen
		TopVascoTallerResumen = Game.GetFormFromFile(0x00000863, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoTallerMarcos
		TopVascoTallerMarcos = Game.GetFormFromFile(0x00000864, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoCompletadoB
		TopVascoCompletadoB = Game.GetFormFromFile(0x00000865, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoTallerPractica
		TopVascoTallerPractica = Game.GetFormFromFile(0x00000866, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !MsgVascoTallerMenu
		MsgVascoTallerMenu = Game.GetFormFromFile(0x00000847, "ElSecretoDeVasco.esm") as Message
	EndIf
	If !TopVascoAlmacenTipos
		TopVascoAlmacenTipos = Game.GetFormFromFile(0x00000867, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoAlmacenUbicacion
		TopVascoAlmacenUbicacion = Game.GetFormFromFile(0x00000868, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !TopVascoAlmacenRegreso
		TopVascoAlmacenRegreso = Game.GetFormFromFile(0x00000869, "ElSecretoDeVasco.esm") as Topic
	EndIf
	If !HelpTransceiverHotkey
		HelpTransceiverHotkey = Game.GetFormFromFile(0x00000848, "ElSecretoDeVasco.esm") as Message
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
	If !FormWorkbenchIndustrial
		FormWorkbenchIndustrial = Game.GetFormFromFile(0x001F50AD, "Starfield.esm")
	EndIf
	If !FormPackinDummy
		FormPackinDummy = Game.GetFormFromFile(0x00015804, "Starfield.esm")
	EndIf
	If !FormAirlockSwitch02
		FormAirlockSwitch02 = Game.GetFormFromFile(0x001B1864, "Starfield.esm")
	EndIf
	If !FormAirlockSwitch04
		FormAirlockSwitch04 = Game.GetFormFromFile(0x001B1861, "Starfield.esm")
	EndIf
	If !KwdAnimFurnWorkbench
		KwdAnimFurnWorkbench = Game.GetFormFromFile(0x0001A21C, "Starfield.esm") as Keyword
	EndIf
	If !KwdAirlockGen
		KwdAirlockGen = Game.GetFormFromFile(0x00178B0A, "Starfield.esm") as Keyword
	EndIf
	If !KwdAirlockInd
		KwdAirlockInd = Game.GetFormFromFile(0x002C8CBE, "Starfield.esm") as Keyword
	EndIf
	If !KwdKitInd
		KwdKitInd = Game.GetFormFromFile(0x001E8E22, "Starfield.esm") as Keyword
	EndIf
	If !KwdKitMil
		KwdKitMil = Game.GetFormFromFile(0x001E8E21, "Starfield.esm") as Keyword
	EndIf
	If !KwdKitSci
		KwdKitSci = Game.GetFormFromFile(0x001E8E23, "Starfield.esm") as Keyword
	EndIf
	If !KwdKitHyd
		KwdKitHyd = Game.GetFormFromFile(0x001E8E1A, "Starfield.esm") as Keyword
	EndIf
EndFunction

Function ApplyUpgradeIfNeeded()
	ResolveUpgradedProperties()
	If CurrentVersion < ModVersion
		Int prevVer = CurrentVersion
		CurrentVersion = ModVersion
		bNeedsUpgradeRefresh = True
		If prevVer > 0 && prevVer < 240 && GetStage() >= 20 && GetStage() < 100
			bShowHotkeyTipOnUpgrade = True
		EndIf
		If GetStage() == 70 && !HasMaterialsForStage(70)
			bExplainedLodgeWorkshop = False
		ElseIf prevVer < 220 && GetStage() == 70 && HasMaterialsForStage(70) && !HasPlacedSolidStorageAtOutpost()
			PendingReturnBriefStage = 70
		EndIf
	EndIf
	If GetStage() >= 100 && !IsCompleted()
		CompleteQuest()
	EndIf
	If bAct1RewardGranted && !bLegacyCarryWeightMigrated
		GrantOrMigrateAct1CarryBonus(True)
	EndIf
EndFunction

Actor Function ResolveUniqueVasco()
	ActorBase vascoBase = Game.GetFormFromFile(0x000057BB, "Starfield.esm") as ActorBase
	If vascoBase
		Return vascoBase.GetUniqueActor()
	EndIf
	Return None
EndFunction

Actor Function GetVascoActor()
	Actor v = Alias_Vasco.GetActorReference()
	If !v && Alias_Vasco
		v = ResolveUniqueVasco()
		If v
			Alias_Vasco.ForceRefTo(v)
		EndIf
	EndIf
	Return v
EndFunction

ElSecretoDeVasco_Act2Controller Function GetAct2Controller()
	Return Game.GetFormFromFile(0x00000821, "ElSecretoDeVasco.esm") as ElSecretoDeVasco_Act2Controller
EndFunction

ElSecretoDeVasco_Act3Controller Function GetAct3Controller()
	Return Game.GetFormFromFile(0x00000825, "ElSecretoDeVasco.esm") as ElSecretoDeVasco_Act3Controller
EndFunction

Function SyncVascoFollowAlias()
	SyncAllVascoIsolation()
EndFunction

Function CheckMQ101AndSyncState()
	RepairAliases()
	Actor vasco = GetVascoActor()

	If MQ101Quest && !MQ101Quest.GetStageDone(1800)
		If vasco
			vasco.BlockActivation(False)
		EndIf
		StartTimer(5.0, TimerMQ101Poll)
		Return
	EndIf

	CancelTimer(TimerMQ101Poll)
	Message.ClearHelpMessages()
	Int st = GetStage()
	If st < 10
		SetStage(10)
		st = 10
	EndIf
	If st >= 10
		EnsureTransceiverInInventory()
	EndIf

	CheckExistingOutpostBuildings()
	st = GetStage()
	EnsureCurrentObjectiveDisplayed()
	If st == 70 && !HasMaterialsForStage(70)
		EvaluateStageMaterials(70, False)
	EndIf
	bNeedsUpgradeRefresh = False
	If bShowHotkeyTipOnUpgrade
		bShowHotkeyTipOnUpgrade = False
		If HelpTransceiverHotkey
			HelpTransceiverHotkey.ShowAsHelpMessage("SEV_TransceiverTip", 8.0, 0.0, 1, "")
		EndIf
	EndIf
	SyncAllVascoIsolation()
	CheckOutpostReturnBriefing(False)
	If PendingReturnBriefStage > 0
		StartTimer(2.0, TimerReturnOutpostPoll)
	EndIf
EndFunction

Function RepairAliases()
	ResolveUpgradedProperties()
	If Alias_Vasco
		Actor vCur = Alias_Vasco.GetActorReference()
		Actor vUniq = ResolveUniqueVasco()
		If vUniq && vCur != vUniq
			Alias_Vasco.ForceRefTo(vUniq)
		EndIf
	EndIf
	If AmoliRef && !Alias_Amoli.GetRef()
		Alias_Amoli.ForceRefTo(AmoliRef)
	EndIf
	If WenRef && !Alias_Wen.GetRef()
		Alias_Wen.ForceRefTo(WenRef)
	EndIf
	If LodgeBenchRef && Alias_LodgeBench.GetRef() != LodgeBenchRef
		Alias_LodgeBench.ForceRefTo(LodgeBenchRef)
	EndIf
	SpaceshipReference homeShip = Game.GetPlayerHomeSpaceShip()
	If homeShip
		Alias_PlayerShip.ForceRefTo(homeShip)
	EndIf
EndFunction

Function RegisterEvents()
	Actor playerRef = Game.GetPlayer()
	RegisterForRemoteEvent(playerRef, "OnPlayerLoadGame")
	RegisterForRemoteEvent(playerRef, "OnHomeShipSet")
	RegisterForRemoteEvent(playerRef, "OnItemAdded")
	RegisterForRemoteEvent(playerRef, "OnLocationChange")
	RegisterForRemoteEvent(playerRef, "OnExitShipInterior")
	RegisterForRemoteEvent(playerRef, "OnEnterOutpostBeaconMode")
	RegisterForRemoteEvent(playerRef, "OnOutpostPlaced")
	RegisterForRemoteEvent(Alias_Outpost, "OnWorkshopMode")
	RegisterForRemoteEvent(Alias_Outpost, "OnWorkshopFlyCam")
	RegisterForRemoteEvent(Alias_Outpost, "OnWorkshopObjectPlaced")
	RegisterForRemoteEvent(Alias_Outpost, "OnOutpostItemPowerOn")
	RegisterForRemoteEvent(Alias_Outpost, "OnWorkshopOutputLink")
	RegisterShipEvents(Game.GetPlayerHomeSpaceShip())
EndFunction

Function RegisterShipEvents(SpaceshipReference akShip)
	If LastRegisteredShip && LastRegisteredShip != akShip
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipTakeOff")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipScan")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipLanding")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnItemAdded")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnLocationChange")
	EndIf
	LastRegisteredShip = akShip
	If akShip
		Alias_PlayerShip.ForceRefTo(akShip)
		RegisterForRemoteEvent(akShip, "OnShipTakeOff")
		RegisterForRemoteEvent(akShip, "OnShipScan")
		RegisterForRemoteEvent(akShip, "OnShipLanding")
		RegisterForRemoteEvent(akShip, "OnItemAdded")
		RegisterForRemoteEvent(akShip, "OnLocationChange")
	EndIf
EndFunction

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterShipEvents(akShip)
EndEvent

Function EnsureCurrentObjectiveDisplayed()
	Int st = GetStage()
	If st >= 10 && st < 100
		If (st == 50 || st == 60 || st == 70 || st == 80) && !HasMaterialsForStage(st)
			If IsObjectiveDisplayed(st)
				SetObjectiveDisplayed(st, False)
			EndIf
			If !bWaitingSupply
				EvaluateStageMaterials(st, False)
			EndIf
			Return
		EndIf
		If !IsObjectiveDisplayed(st) && !IsObjectiveCompleted(st)
			SetObjectiveDisplayed(st, True, True)
		EndIf
	EndIf
EndFunction

Function EnsureTransceiverInInventory()
	Actor playerRef = Game.GetPlayer()
	If playerRef && TransceiverItem && playerRef.GetItemCount(TransceiverItem) == 0
		playerRef.AddItem(TransceiverItem, 1, False)
	EndIf
EndFunction

Bool Function HasOtherLockedCompanionConflict()
	SQ_CompanionsScript compMgr = SQCompanions as SQ_CompanionsScript
	If !compMgr
		Return False
	EndIf
	Actor activeComp = compMgr.GetActiveActor()
	If activeComp && activeComp != GetVascoActor() && activeComp.GetValue(AVLockedIn) >= 1.0
		Return True
	EndIf
	Return False
EndFunction

Function HandleVascoInteract()
	If bMenuBusy || bIntroBusy || GetStage() != 10
		Return
	EndIf
	RepairAliases()
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf

	bMenuBusy = True
	Int btn = MsgVascoStartMenu.Show()
	If btn == 0
		If HasOtherLockedCompanionConflict()
			MsgOtherCompanionLocked.Show()
			SpeakLine(vasco, TopVascoBloqueoOtro, True)
		Else
			bMenuBusy = False
			StartAct1WithVasco()
			Return
		EndIf
	ElseIf btn == 1
		bMenuBusy = False
		RunExplicitVanillaDialogue(vasco)
		Return
	EndIf
	bMenuBusy = False
EndFunction

Function StartAct1WithVasco()
	If bIntroBusy || GetStage() >= 20
		Return
	EndIf
	bIntroBusy = True

	Actor vasco = GetVascoActor()
	If vasco
		BringVascoCloseToPlayer(12.0)
		ApplyVascoMissionSilence(True, True, True)
		Alias_VascoFollow.ForceRefTo(vasco)
		vasco.EvaluatePackage(True)
		Int wt = 0
		While vasco.IsTalking() && wt < 12
			Utility.Wait(0.25)
			wt += 1
		EndWhile
	EndIf

	Message.ClearHelpMessages()
	EnsureTransceiverInInventory()
	SetObjectiveCompleted(10, True)
	SetStage(20)
	SetObjectiveDisplayed(20, True, True)

	If vasco && TopVascoIntro
		SpeakLine(vasco, TopVascoIntro, True)
		Utility.Wait(13.9)
		If TopVascoIntroB
			SpeakLine(vasco, TopVascoIntroB, True)
			Utility.Wait(5.1)
		EndIf
		If TopVascoIntroC
			SpeakLine(vasco, TopVascoIntroC, True)
			Utility.Wait(8.3)
		EndIf
	EndIf

	Actor playerRef = Game.GetPlayer()
	If playerRef && TopPlayerAcepta
		playerRef.Say(TopPlayerAcepta, None, True)
		Utility.Wait(7.1)
	EndIf

	SyncAllVascoIsolation()

	If vasco && TopVascoDespegar
		SpeakLine(vasco, TopVascoDespegar, True)
	EndIf
	If HelpTransceiverHotkey
		HelpTransceiverHotkey.ShowAsHelpMessage("SEV_TransceiverTip", 8.0, 0.0, 1, "")
	EndIf

	If IsInJemisonOrbit()
		AdvanceToStage(30)
	EndIf

	bIntroBusy = False
EndFunction

Int Function GetTotalCount(Form akItem)
	Actor p = Game.GetPlayer()
	Int total = p.GetItemCount(akItem)
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship
		total += ship.GetItemCount(akItem)
	EndIf
	Return total
EndFunction

Bool Function HasMaterialsForStage(Int aiStage)
	If aiStage == 50
		Return GetTotalCount(ResIron) >= 5 && GetTotalCount(ResAluminum) >= 4 && GetTotalCount(ResTungsten) >= 2
	ElseIf aiStage == 60
		Return GetTotalCount(ResAluminum) >= 4 && GetTotalCount(ResCopper) >= 3 && GetTotalCount(ResBeryllium) >= 2
	ElseIf aiStage == 70
		Return GetTotalCount(ResAdaptiveFrame) >= 3 && GetTotalCount(ResIron) >= 6 && GetTotalCount(ResAluminum) >= 5
	ElseIf aiStage == 80
		Return GetTotalCount(ResAluminum) >= 15 && GetTotalCount(ResLead) >= 8 && GetTotalCount(ResSealant) >= 7 && GetTotalCount(ResIron) >= 3
	EndIf
	Return True
EndFunction

Function SpeakLine(Actor akSpeaker, Topic akTopic, Bool abInHead = True)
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
	SpaceshipReference shipSpeak = Game.GetPlayerHomeSpaceShip()
	Bool inSpace = shipSpeak && !shipSpeak.IsLanded() && (shipSpeak.IsInSpace() || (p && p.IsInSpace()))
	Bool isVasco = (akSpeaker == GetVascoActor())
	If isVasco
		If p && !inSpace && !p.IsInInterior()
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
		Utility.Wait(0.15)
	EndIf
	LastSpokenTopic = akTopic
	LastSpokenTime = Utility.GetCurrentRealTime()
	If isVasco
		akSpeaker.Say(akTopic, None, True)
		If !inSpace && akSpeaker.Is3DLoaded() && p && !p.IsInInterior()
			StartTimer(0.6, TimerVascoVoiceEscort)
		EndIf
	Else
		akSpeaker.Say(akTopic, None, abInHead)
	EndIf
	Utility.Wait(0.35)
	bSpeechBusy = False
EndFunction

Function SpeakPlayerAndVasco(Topic akPlayerTop, Float afDelay, Topic akVascoTop)
	Actor playerRef = Game.GetPlayer()
	Actor vasco = GetVascoActor()
	If akPlayerTop
		playerRef.Say(akPlayerTop, None, True)
		Utility.Wait(afDelay)
	EndIf
	If akVascoTop && vasco
		SpeakLine(vasco, akVascoTop, True)
	EndIf
EndFunction

Function SetSupplyMarker(Int aiObjIndex, Bool abShow)
	If abShow
		SetObjectiveDisplayed(aiObjIndex, True, False)
	ElseIf IsObjectiveDisplayed(aiObjIndex)
		SetObjectiveDisplayed(aiObjIndex, False)
	EndIf
EndFunction

Function HideAllSupplyMarkers()
	SetSupplyMarker(201, False)
	SetSupplyMarker(202, False)
	SetSupplyMarker(203, False)
	SetSupplyMarker(204, False)
	SetSupplyMarker(205, False)
	bWaitingSupply = False
	CancelTimer(TimerSupplyPoll)
	SyncVascoWorkshopBlock()
EndFunction

Function PlayStorageGuideLines(Actor akVasco, Topic akIntroTopic, Float afIntroWait)
	ResolveUpgradedProperties()
	If akVasco && akIntroTopic
		SpeakLine(akVasco, akIntroTopic, True)
		Utility.Wait(afIntroWait)
	EndIf
	If akVasco && TopVascoAlmacenTipos
		SpeakLine(akVasco, TopVascoAlmacenTipos, True)
		Utility.Wait(14.45)
	EndIf
	If akVasco && TopVascoAlmacenUbicacion
		SpeakLine(akVasco, TopVascoAlmacenUbicacion, True)
	EndIf
EndFunction

Function EvaluateStageMaterials(Int aiStage, Bool abAnnounce)
	Actor vasco = GetVascoActor()
	If HasMaterialsForStage(aiStage)
		HideAllSupplyMarkers()
		SetObjectiveDisplayed(aiStage, True, True)
		If abAnnounce
			If aiStage == 50
				SpeakLine(vasco, TopVascoExtractor, True)
			ElseIf aiStage == 60
				SpeakLine(vasco, TopVascoEnergia, True)
			ElseIf aiStage == 70
				PlayStorageGuideLines(vasco, TopVascoAlmacenOk, 8.2)
			ElseIf aiStage == 80
				SpeakLine(vasco, TopVascoRefugio, True)
			EndIf
		EndIf
		Return
	EndIf

	bWaitingSupply = True
	Bool needAl = False
	Bool needFe = False
	Bool showLodge = False
	If IsObjectiveDisplayed(aiStage)
		SetObjectiveDisplayed(aiStage, False)
	EndIf

	If aiStage == 50
		needFe = GetTotalCount(ResIron) < 5
		needAl = GetTotalCount(ResAluminum) < 4
		SetSupplyMarker(201, True)
		SetSupplyMarker(202, True)
		SetSupplyMarker(203, False)
		SetSupplyMarker(204, needAl)
		SetSupplyMarker(205, needFe)
		If abAnnounce
			SpeakPlayerAndVasco(TopPlayerFaltaExt, 6.2, TopVascoFaltaExt)
		EndIf
	ElseIf aiStage == 60
		needAl = GetTotalCount(ResAluminum) < 4
		SetSupplyMarker(201, True)
		SetSupplyMarker(202, True)
		SetSupplyMarker(203, False)
		SetSupplyMarker(204, needAl)
		SetSupplyMarker(205, False)
		If abAnnounce
			SpeakLine(vasco, TopVascoFaltaPow, True)
		EndIf
	ElseIf aiStage == 70
		Int missingFrames = 3 - GetTotalCount(ResAdaptiveFrame)
		If missingFrames < 0
			missingFrames = 0
		EndIf
		needAl = GetTotalCount(ResAluminum) < (5 + missingFrames)
		needFe = GetTotalCount(ResIron) < (6 + missingFrames)
		showLodge = missingFrames > 0
		SetSupplyMarker(201, True)
		SetSupplyMarker(202, True)
		If showLodge
			SetObjectiveDisplayed(203, True, True)
		Else
			SetSupplyMarker(203, False)
		EndIf
		SetSupplyMarker(204, needAl)
		SetSupplyMarker(205, needFe)
		SyncVascoWorkshopBlock()
		If abAnnounce
			SpeakPlayerAndVasco(TopPlayerFaltaMarcos, 5.9, TopVascoFaltaMarcos)
		EndIf
	ElseIf aiStage == 80
		needAl = GetTotalCount(ResAluminum) < 15
		needFe = GetTotalCount(ResIron) < 3
		SetSupplyMarker(201, True)
		SetSupplyMarker(202, True)
		SetSupplyMarker(203, False)
		SetSupplyMarker(204, needAl)
		SetSupplyMarker(205, needFe)
		If abAnnounce
			SpeakLine(vasco, TopVascoRefugio, True)
		EndIf
	EndIf

	StartTimer(2.0, TimerSupplyPoll)
EndFunction

Bool Function IsPlayerInLodgeBasement()
	Actor p = Game.GetPlayer()
	If !p || !p.IsInInterior() || !LodgeBenchRef
		Return False
	EndIf
	Cell pCell = p.GetParentCell()
	Cell lCell = LodgeBenchRef.GetParentCell()
	If !pCell || !lCell || pCell != lCell
		Return False
	EndIf
	Return p.GetPositionZ() <= (LodgeBenchRef.GetPositionZ() + 2.2) && p.GetDistance(LodgeBenchRef) < 20.0
EndFunction

Function SyncVascoWorkshopBlock()
	SyncAllVascoIsolation()
EndFunction

Bool Function IsAct1IntroBusy()
	Return bIntroBusy
EndFunction

ReferenceAlias Function GetSilentWaitAlias()
	Return GetAlias(9) as ReferenceAlias
EndFunction

Message Function GetMissionInteractMenu()
	Return Game.GetFormFromFile(0x00000F05, "ElSecretoDeVasco.esm") as Message
EndFunction

Bool Function IsAnyActActive()
	Int st = GetStage()
	If (st >= 20 && st < 100) || bIntroBusy
		Return True
	EndIf
	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	If act2 && ((act2.GetStage() >= 20 && act2.GetStage() < 120) || act2.IsAct2IntroBusy())
		Return True
	EndIf
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && ((act3.GetStage() >= 20 && act3.GetStage() < 120) || act3.IsAct3IntroBusy())
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsAnyOfferPending()
	If GetStage() == 10
		Return True
	EndIf
	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	If GetStage() >= 100 && act2 && act2.GetStage() < 20
		Return True
	EndIf
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act2 && act2.GetStage() >= 120 && act3 && act3.GetStage() < 20
		Return True
	EndIf
	Return False
EndFunction

Function SilenceIdleChatter(Actor akVasco, Bool abSilence)
	If !akVasco
		Return
	EndIf
	ActorValue avMin = Game.GetFormFromFile(0x000002CC, "Starfield.esm") as ActorValue
	ActorValue avMax = Game.GetFormFromFile(0x000002CD, "Starfield.esm") as ActorValue
	If abSilence
		If avMin
			Float cMin = akVasco.GetValue(avMin)
			If !bIdleChatterSilenced && cMin > 0.0 && cMin < 90000.0
				SavedIdleChatterMin = cMin
			EndIf
			akVasco.SetValue(avMin, -1.0)
		EndIf
		If avMax
			Float cMax = akVasco.GetValue(avMax)
			If !bIdleChatterSilenced && cMax > 0.0 && cMax < 90000.0
				SavedIdleChatterMax = cMax
			EndIf
			akVasco.SetValue(avMax, -1.0)
		EndIf
		bIdleChatterSilenced = True
	ElseIf bIdleChatterSilenced
		If avMin
			Float rMin = SavedIdleChatterMin
			If rMin <= 0.0 || rMin >= 90000.0
				rMin = 15.0
			EndIf
			akVasco.SetValue(avMin, rMin)
		EndIf
		If avMax
			Float rMax = SavedIdleChatterMax
			If rMax <= 0.0 || rMax >= 90000.0
				rMax = 30.0
			EndIf
			akVasco.SetValue(avMax, rMax)
		EndIf
		bIdleChatterSilenced = False
	EndIf
EndFunction

Function ApplyVascoMissionSilence(Bool abFollowing, Bool abLockRole, Bool abResetAI = False)
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf
	SilenceIdleChatter(vasco, True)
	vasco.BlockActivation(True, False)
	ReferenceAlias waitAlias = GetSilentWaitAlias()
	If abFollowing
		If waitAlias && waitAlias.GetRef()
			waitAlias.Clear()
		EndIf
		vasco.SetPlayerTeammate(False, False, False)
		vasco.SetValue(AVLockedIn, 1.0)
		If abLockRole
			If CrewVascoQuest && CrewVascoQuest.GetStageDone(1) && !CrewVascoQuest.GetStageDone(50)
				CrewVascoQuest.SetStage(50)
			EndIf
			SQ_CrewScript crewMgr = SQCrew as SQ_CrewScript
			If crewMgr
				crewMgr.SetRoleAvailable(vasco, False)
				crewMgr.SetRoleActive(vasco, False)
			EndIf
		EndIf
	ElseIf !bVanillaDialogueTemp
		vasco.SetValue(AVLockedIn, 0.0)
		vasco.SetPlayerTeammate(False, False, False)
		If waitAlias && waitAlias.GetRef() != vasco
			waitAlias.ForceRefTo(vasco)
		EndIf
	EndIf
	vasco.EvaluatePackage(abResetAI)
EndFunction

Function ReleaseVascoMissionSilence(Bool abRestoreCrewRole, Bool abKeepOfferBlock)
	Actor vasco = GetVascoActor()
	Alias_VascoFollow.Clear()
	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	If act2
		act2.Alias_VascoFollow.Clear()
	EndIf
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3
		act3.Alias_VascoFollow.Clear()
	EndIf
	ReferenceAlias waitAlias = GetSilentWaitAlias()
	If waitAlias
		waitAlias.Clear()
	EndIf
	If !vasco
		Return
	EndIf
	SilenceIdleChatter(vasco, False)
	vasco.SetValue(AVLockedIn, 0.0)
	vasco.SetPlayerTeammate(False, False, False)
	If abRestoreCrewRole
		SQ_CrewScript crewMgr = SQCrew as SQ_CrewScript
		If crewMgr
			crewMgr.SetRoleAvailable(vasco, True)
		EndIf
	EndIf
	vasco.BlockActivation(abKeepOfferBlock, False)
	vasco.EvaluatePackage(True)
EndFunction

Function RunExplicitVanillaDialogue(Actor akVasco)
	If !akVasco || bVanillaDialogueTemp
		Return
	EndIf
	bVanillaDialogueTemp = True
	ReferenceAlias waitAlias = GetSilentWaitAlias()
	If waitAlias
		waitAlias.Clear()
	EndIf
	SilenceIdleChatter(akVasco, False)
	SQ_CrewScript crewMgr = SQCrew as SQ_CrewScript
	If crewMgr
		crewMgr.SetRoleAvailable(akVasco, True)
	EndIf
	akVasco.BlockActivation(False)
	akVasco.EvaluatePackage(True)
	akVasco.Activate(Game.GetPlayer(), True)
	Utility.Wait(1.0)
	Int w = 0
	While akVasco.IsInDialogueWithPlayer() && w < 240
		Utility.Wait(0.5)
		w += 1
	EndWhile
	bVanillaDialogueTemp = False
	SyncAllVascoIsolation()
EndFunction

Function SyncAllVascoIsolation()
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf
	If MQ101Quest && !MQ101Quest.GetStageDone(1800)
		Alias_VascoFollow.Clear()
		ReferenceAlias waitAlias = GetSilentWaitAlias()
		If waitAlias
			waitAlias.Clear()
		EndIf
		vasco.BlockActivation(False)
		Return
	EndIf
	If bVanillaDialogueTemp
		Return
	EndIf

	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	Bool a3Active = act3 && ((act3.GetStage() >= 20 && act3.GetStage() < 120) || act3.IsAct3IntroBusy())
	Bool a2Active = !a3Active && act2 && ((act2.GetStage() >= 20 && act2.GetStage() < 120) || act2.IsAct2IntroBusy())
	Bool a1Active = !a3Active && !a2Active && ((GetStage() >= 20 && GetStage() < 100) || bIntroBusy)

	If a3Active
		Alias_VascoFollow.Clear()
		If act2
			act2.Alias_VascoFollow.Clear()
		EndIf
		act3.Alias_VascoFollow.ForceRefTo(vasco)
		ApplyVascoMissionSilence(True, True)
	ElseIf a2Active
		Alias_VascoFollow.Clear()
		If act3
			act3.Alias_VascoFollow.Clear()
		EndIf
		act2.Alias_VascoFollow.ForceRefTo(vasco)
		ApplyVascoMissionSilence(True, True)
	ElseIf a1Active
		If act2
			act2.Alias_VascoFollow.Clear()
		EndIf
		If act3
			act3.Alias_VascoFollow.Clear()
		EndIf
		Alias_VascoFollow.ForceRefTo(vasco)
		ApplyVascoMissionSilence(True, True)
	ElseIf IsAnyOfferPending()
		Alias_VascoFollow.Clear()
		If act2
			act2.Alias_VascoFollow.Clear()
		EndIf
		If act3
			act3.Alias_VascoFollow.Clear()
		EndIf
		ApplyVascoMissionSilence(False, False)
	Else
		ReleaseVascoMissionSilence(True, False)
	EndIf
EndFunction

Bool Function ShouldHandleLodgeWorkshopInteract()
	Return GetStage() == 70 && bWaitingSupply && GetTotalCount(ResAdaptiveFrame) < 3 && IsPlayerInLodgeBasement()
EndFunction

Function HandleVascoActiveMissionInteract()
	If bMenuBusy || bIntroBusy || bWorkshopTalking
		Return
	EndIf
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf
	Message missionMenu = GetMissionInteractMenu()
	If !missionMenu
		OpenTransceiverMenu()
		Return
	EndIf

	bMenuBusy = True
	Int btn = missionMenu.Show()
	bMenuBusy = False

	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	Bool a3Active = act3 && act3.GetStage() >= 20 && act3.GetStage() < 120
	Bool a2Active = !a3Active && act2 && act2.GetStage() >= 20 && act2.GetStage() < 120

	If btn == 0
		If a3Active
			act3.ReplayAct3StepVoice()
		ElseIf a2Active
			act2.ReplayAct2StepVoice()
		Else
			ReplayCurrentStepVoice()
		EndIf
	ElseIf btn == 1
		OpenTransceiverMenu()
	ElseIf btn == 2
		vasco.OpenInventory(True)
	ElseIf btn == 3
		vasco.StopCombat()
		If a3Active
			act3.BringVascoCloseToPlayer(4.0)
		ElseIf a2Active
			act2.BringVascoCloseToPlayer(4.0)
		Else
			BringVascoCloseToPlayer(4.0)
		EndIf
		SyncAllVascoIsolation()
		MsgVascoCalled.Show()
	EndIf
EndFunction

Function PlayLodgeWorkshopLesson()
	If bWorkshopTalking
		Return
	EndIf
	bWorkshopTalking = True
	ResolveUpgradedProperties()
	Actor vasco = GetVascoActor()
	If vasco && LodgeBenchRef
		If vasco.GetParentCell() != LodgeBenchRef.GetParentCell() || vasco.GetDistance(LodgeBenchRef) > 8.0
			vasco.MoveTo(LodgeBenchRef)
			vasco.EvaluatePackage()
		EndIf
		vasco.BlockActivation(True, False)
	EndIf
	If vasco && TopVascoTallerResumen
		SpeakLine(vasco, TopVascoTallerResumen, True)
		Utility.Wait(16.35)
	EndIf
	If vasco && TopVascoTallerMarcos
		SpeakLine(vasco, TopVascoTallerMarcos, True)
		Utility.Wait(10.95)
	EndIf
	If vasco && TopVascoTallerPractica
		SpeakLine(vasco, TopVascoTallerPractica, True)
		Utility.Wait(11.6)
	EndIf
	bWorkshopTalking = False
	SyncVascoWorkshopBlock()
EndFunction

Function HandleVascoWorkshopInteract()
	If bMenuBusy || bWorkshopTalking || GetStage() != 70
		Return
	EndIf
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf
	ResolveUpgradedProperties()
	If !ShouldHandleLodgeWorkshopInteract()
		HandleVascoActiveMissionInteract()
		Return
	EndIf
	bMenuBusy = True
	Int btn = MsgVascoTallerMenu.Show()
	If btn == 0
		bMenuBusy = False
		PlayLodgeWorkshopLesson()
		Return
	ElseIf btn == 1
		MsgRecipeMarcos.Show()
		ShowSupplyCounts()
	ElseIf btn == 2
		bMenuBusy = False
		RunExplicitVanillaDialogue(vasco)
		Return
	EndIf
	bMenuBusy = False
EndFunction

Function CheckLodgeWorkshopArrival()
	If bExplainedLodgeWorkshop || bWorkshopTalking || GetStage() != 70 || GetTotalCount(ResAdaptiveFrame) >= 3
		Return
	EndIf
	If IsPlayerInLodgeBasement()
		bExplainedLodgeWorkshop = True
		PlayLodgeWorkshopLesson()
	EndIf
EndFunction

Bool Function IsPlayerAtOutpost()
	Actor p = Game.GetPlayer()
	ObjectReference outpostRef = Alias_Outpost.GetRef()
	If !p || !outpostRef || p.IsInSpace() || p.IsInInterior()
		Return False
	EndIf
	If !outpostRef.Is3DLoaded()
		Return False
	EndIf
	Float d = p.GetDistance(outpostRef)
	Return d >= 0.0 && d < 220.0
EndFunction

Function CheckOutpostReturnBriefing(Bool abForceAtOutpost = False)
	If PendingReturnBriefStage <= 0 || bOutpostBriefingBusy || bWaitingSupply
		Return
	EndIf
	If GetStage() != PendingReturnBriefStage
		PendingReturnBriefStage = 0
		CancelTimer(TimerReturnOutpostPoll)
		Return
	EndIf
	If !abForceAtOutpost && !IsPlayerAtOutpost()
		Return
	EndIf
	Int st = PendingReturnBriefStage
	PendingReturnBriefStage = 0
	CancelTimer(TimerReturnOutpostPoll)
	bOutpostBriefingBusy = True
	ResolveUpgradedProperties()
	Actor vasco = GetVascoActor()
	BringVascoNearPlayerOutside()
	Utility.Wait(0.8)
	If st == 70
		PlayStorageGuideLines(vasco, TopVascoAlmacenRegreso, 8.85)
	ElseIf st == 50
		SpeakLine(vasco, TopVascoExtractor, True)
	ElseIf st == 60
		SpeakLine(vasco, TopVascoEnergia, True)
	ElseIf st == 80
		SpeakLine(vasco, TopVascoRefugio, True)
	EndIf
	bOutpostBriefingBusy = False
EndFunction

Function CheckSupplyResolved()
	If !bWaitingSupply
		Return
	EndIf
	Int st = GetStage()
	If st == 70 && GetTotalCount(ResAdaptiveFrame) >= 3 && IsObjectiveDisplayed(203)
		SetSupplyMarker(203, False)
		SyncVascoWorkshopBlock()
	EndIf
	If HasMaterialsForStage(st)
		HideAllSupplyMarkers()
		SetObjectiveDisplayed(st, True, True)
		PendingReturnBriefStage = st
		SpeakLine(GetVascoActor(), TopVascoMatsOk, True)
		If IsPlayerAtOutpost()
			Utility.Wait(8.9)
			CheckOutpostReturnBriefing(True)
		Else
			StartTimer(2.0, TimerReturnOutpostPoll)
		EndIf
	EndIf
EndFunction

Event OnTimer(Int aiTimerID)
	If aiTimerID == TimerSupplyPoll && bWaitingSupply
		CheckExistingOutpostBuildings()
		If GetStage() != 70
			Return
		EndIf
		SyncVascoWorkshopBlock()
		CheckLodgeWorkshopArrival()
		CheckSupplyResolved()
		If bWaitingSupply
			StartTimer(2.0, TimerSupplyPoll)
		EndIf
	ElseIf aiTimerID == TimerReturnOutpostPoll && PendingReturnBriefStage > 0
		CheckOutpostReturnBriefing(False)
		If PendingReturnBriefStage > 0
			StartTimer(2.0, TimerReturnOutpostPoll)
		EndIf
	ElseIf aiTimerID == TimerMQ101Poll
		CheckMQ101AndSyncState()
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
			SpaceshipReference sEsc = Game.GetPlayerHomeSpaceShip()
			Bool inSpaceEsc = (sEsc && !sEsc.IsLanded() && (sEsc.IsInSpace() || pEsc.IsInSpace()))
			If vEsc.IsInCombat() || inSpaceEsc || pEsc.IsInInterior()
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

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer, int aiTransferReason)
	If bWaitingSupply
		CheckSupplyResolved()
	EndIf
EndEvent

Bool Function IsInJemisonOrbit()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	Actor p = Game.GetPlayer()
	If ship && ship.IsInSpace() && (ship.IsInLocation(LocJemisonOrbit) || ship.IsInLocation(LocJemisonPlanet))
		Return True
	EndIf
	If p && p.IsInSpace() && (p.IsInLocation(LocJemisonOrbit) || p.IsInLocation(LocJemisonPlanet))
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsLocationBlockedForOutpost(Location akLoc)
	If !akLoc
		Return False
	EndIf
	If akLoc == LocNewAtlantis || akLoc.IsSameLocation(LocNewAtlantis)
		Return True
	EndIf
	If akLoc.HasKeyword(KwdOutpostPreventPlacement) || akLoc.HasKeyword(KwdLocTypeSettlement)
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsValidBuildableLandingOnJemison()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	Actor p = Game.GetPlayer()
	If !ship || !p
		Return False
	EndIf
	If ship.IsInSpace() || p.IsInSpace()
		Return False
	EndIf
	If !ship.IsLanded()
		Return False
	EndIf
	Planet jemisonPlanet = LocJemisonPlanet.GetCurrentPlanet()
	If jemisonPlanet && ship.GetCurrentPlanet() != jemisonPlanet
		Return False
	EndIf
	Location shipLoc = ship.GetCurrentLocation()
	If IsLocationBlockedForOutpost(shipLoc)
		Return False
	EndIf
	Location pLoc = p.GetCurrentLocation()
	If IsLocationBlockedForOutpost(pLoc)
		Return False
	EndIf
	Return ship.IsInLocation(LocJemisonSurface) || (shipLoc != None && shipLoc.HasKeyword(KwdLocTypeSurface))
EndFunction

Function CheckSpaceOrLandingState()
	Int st = GetStage()
	If st == 20 && IsInJemisonOrbit()
		AdvanceToStage(30)
	ElseIf st == 35 && IsValidBuildableLandingOnJemison()
		AdvanceToStage(40)
	EndIf
EndFunction

Function BringVascoNearPlayerOutside()
	Actor p = Game.GetPlayer()
	Actor vasco = GetVascoActor()
	If !p || !vasco || p.IsInSpace() || p.IsInInterior()
		Return
	EndIf
	Float d = vasco.GetDistance(p)
	If !vasco.Is3DLoaded() || vasco.GetParentCell() != p.GetParentCell() || d > 40.0 || d < 0.0
		vasco.MoveTo(p, 2.2, 2.2, 0.0, False)
		vasco.EvaluatePackage()
		Utility.Wait(0.35)
		Return
	EndIf
	vasco.EvaluatePackage()
EndFunction

Function BringVascoCloseToPlayer(Float afMaxDist = 5.0)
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

Function GrantOrMigrateAct1CarryBonus(Bool abIsLegacyMigration)
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf
	Spell ab1 = Game.GetFormFromFile(0x0000081A, "ElSecretoDeVasco.esm") as Spell
	If !ab1
		Return
	EndIf
	If !p.HasSpell(ab1)
		If abIsLegacyMigration && AVCarryWeight
			p.ModValue(AVCarryWeight, -25.0)
		EndIf
		p.AddSpell(ab1, False)
	EndIf
	bLegacyCarryWeightMigrated = True
EndFunction

Function GrantAct1Reward()
	If bAct1RewardGranted
		Return
	EndIf
	bAct1RewardGranted = True

	Actor p = Game.GetPlayer()
	SyncAllVascoIsolation()
	If p
		GrantOrMigrateAct1CarryBonus(False)
		p.AddItem(ItemCredits, 4500, False)
	EndIf
	ObjectReference outpostRef = Alias_Outpost.GetRef()
	If outpostRef
		outpostRef.ModValue(AVHarvesterRateMult, 0.15)
	EndIf
	Game.RewardPlayerXP(500, True)
EndFunction

Function AdvanceToStage(Int aiNewStage)
	If bAdvancingStage
		Return
	EndIf
	Int cur = GetStage()
	If aiNewStage <= cur
		Return
	EndIf
	bAdvancingStage = True
	PendingReturnBriefStage = 0
	CancelTimer(TimerReturnOutpostPoll)

	Message.ClearHelpMessages()
	HideAllSupplyMarkers()
	If cur >= 10 && cur < 100
		SetObjectiveCompleted(cur, True)
	EndIf

	SetStage(aiNewStage)
	Actor vasco = GetVascoActor()

	If aiNewStage == 30
		bReachedOrbit = True
		SetObjectiveDisplayed(30, True, True)
		Utility.Wait(0.5)
		SpeakLine(vasco, TopVascoOrbita, True)
	ElseIf aiNewStage == 35
		SetObjectiveDisplayed(35, True, True)
		SpeakLine(vasco, TopVascoEscaneado, True)
	ElseIf aiNewStage == 40
		SetObjectiveDisplayed(40, True, True)
		If !Game.GetPlayer().IsInInterior()
			BringVascoNearPlayerOutside()
		EndIf
		SpeakPlayerAndVasco(TopPlayerAterrizaje, 3.4, TopVascoAterrizado)
	ElseIf aiNewStage == 50
		SetObjectiveDisplayed(50, True, True)
		BringVascoNearPlayerOutside()
		Utility.Wait(0.5)
		EvaluateStageMaterials(50, True)
	ElseIf aiNewStage == 60
		SetObjectiveDisplayed(60, True, True)
		Utility.Wait(0.5)
		EvaluateStageMaterials(60, True)
	ElseIf aiNewStage == 70
		Utility.Wait(0.5)
		EvaluateStageMaterials(70, True)
	ElseIf aiNewStage == 75
		SetObjectiveDisplayed(75, True, True)
		Utility.Wait(0.5)
		SpeakLine(vasco, TopVascoEnlace, True)
		HelpOutputLink.ShowAsHelpMessage("SEV_OutLink", 10.0, 0.0, 1, "WorkshopMenu")
	ElseIf aiNewStage == 80
		If bHasStructure && bHasCrafting
			bAdvancingStage = False
			AdvanceToStage(100)
			Return
		Else
			SetObjectiveDisplayed(80, True, True)
			Utility.Wait(0.5)
			EvaluateStageMaterials(80, True)
		EndIf
	ElseIf aiNewStage >= 100
		ResolveUpgradedProperties()
		BringVascoCloseToPlayer(5.0)
		Utility.Wait(0.5)
		Actor playerRef = Game.GetPlayer()
		If playerRef && TopPlayerCompletado
			playerRef.Say(TopPlayerCompletado, None, True)
			Utility.Wait(6.7)
		EndIf
		If vasco && TopVascoCompletado
			SpeakLine(vasco, TopVascoCompletado, True)
			Utility.Wait(11.0)
		EndIf
		If vasco && TopVascoCompletadoB
			SpeakLine(vasco, TopVascoCompletadoB, True)
			Utility.Wait(16.75)
		EndIf
		GrantAct1Reward()
		MsgAct1Complete.Show()
		CompleteQuest()
	EndIf
	bAdvancingStage = False
EndFunction

Event SpaceshipReference.OnShipTakeOff(SpaceshipReference akSender, bool abComplete)
	If abComplete && GetStage() == 20
		AdvanceToStage(30)
	EndIf
EndEvent

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayer()
		If GetStage() < 10
			CheckMQ101AndSyncState()
		Else
			SyncVascoWorkshopBlock()
			CheckLodgeWorkshopArrival()
			CheckOutpostReturnBriefing(False)
			CheckSpaceOrLandingState()
		EndIf
	EndIf
EndEvent

Event SpaceshipReference.OnLocationChange(SpaceshipReference akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayerHomeSpaceShip()
		CheckSpaceOrLandingState()
	EndIf
EndEvent

Event SpaceshipReference.OnShipScan(SpaceshipReference akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	If GetStage() == 30
		Planet jemisonPlanet = LocJemisonPlanet.GetCurrentPlanet()
		If !aPlanet || !jemisonPlanet || aPlanet.GetCurrentPlanet() == jemisonPlanet
			AdvanceToStage(35)
		EndIf
	EndIf
EndEvent

Event SpaceshipReference.OnShipLanding(SpaceshipReference akSender, bool abComplete)
	If !abComplete
		Return
	EndIf
	If !IsValidBuildableLandingOnJemison()
		Return
	EndIf
	Int st = GetStage()
	If st == 35
		AdvanceToStage(40)
	ElseIf st == 30 && bReachedOrbit
		SetObjectiveCompleted(30, True)
		SetStage(35)
		SetObjectiveCompleted(35, True)
		AdvanceToStage(40)
	EndIf
EndEvent

Event Actor.OnExitShipInterior(Actor akSender, ObjectReference akShip)
	If akSender == Game.GetPlayer() && GetStage() >= 20 && !akSender.IsInSpace() && !akSender.IsInInterior()
		BringVascoNearPlayerOutside()
		CheckOutpostReturnBriefing(False)
	EndIf
EndEvent

Event Actor.OnEnterOutpostBeaconMode(Actor akSource)
	If GetStage() == 40
		HelpFlycam.ShowAsHelpMessage("SEV_Flycam", 6.0, 0.0, 1, "WorkshopMenu")
	EndIf
EndEvent

Event Actor.OnOutpostPlaced(Actor akSource, ObjectReference akOutpostBeacon)
	If akOutpostBeacon
		Alias_Outpost.ForceRefTo(akOutpostBeacon)
		If bAct1RewardGranted
			akOutpostBeacon.ModValue(AVHarvesterRateMult, 0.15)
		EndIf
	EndIf
	If GetStage() == 40
		AdvanceToStage(50)
	EndIf
EndEvent

Bool Function IsSolidStorageRef(ObjectReference akRef)
	ResolveUpgradedProperties()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (FormStorageSolidSm && b == FormStorageSolidSm) || (FormStorageSolidMed && b == FormStorageSolidMed) || (FormStorageSolidLarge && b == FormStorageSolidLarge) || akRef.HasKeyword(KwdStorage)
EndFunction

Bool Function IsCraftingBenchRef(ObjectReference akRef)
	ResolveUpgradedProperties()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (KwdAnimFurnWorkbench && akRef.HasKeyword(KwdAnimFurnWorkbench)) || (FormWorkbenchIndustrial && b == FormWorkbenchIndustrial) || akRef.HasKeyword(KwdCrafting)
EndFunction

Bool Function IsOutpostStructureRef(ObjectReference akRef, Int aiStage)
	ResolveUpgradedProperties()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If akRef.HasKeyword(KwdStructures)
		Return True
	EndIf
	If (KwdAirlockGen && akRef.HasKeyword(KwdAirlockGen)) || (KwdAirlockInd && akRef.HasKeyword(KwdAirlockInd))
		Return True
	EndIf
	If (KwdKitInd && akRef.HasKeyword(KwdKitInd)) || (KwdKitMil && akRef.HasKeyword(KwdKitMil)) || (KwdKitSci && akRef.HasKeyword(KwdKitSci)) || (KwdKitHyd && akRef.HasKeyword(KwdKitHyd))
		Return True
	EndIf
	If (FormAirlockSwitch02 && b == FormAirlockSwitch02) || (FormAirlockSwitch04 && b == FormAirlockSwitch04)
		Return True
	EndIf
	If aiStage == 80 && FormPackinDummy && b == FormPackinDummy
		Return True
	EndIf
	Return False
EndFunction

Bool Function HasPlacedSolidStorageAtOutpost()
	ResolveUpgradedProperties()
	ObjectReference outpostRef = Alias_Outpost.GetRef()
	If !outpostRef || !outpostRef.Is3DLoaded()
		Return False
	EndIf
	If FormStorageSolidSm && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidSm, outpostRef, 220.0) != None
		Return True
	EndIf
	If FormStorageSolidMed && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidMed, outpostRef, 220.0) != None
		Return True
	EndIf
	If FormStorageSolidLarge && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidLarge, outpostRef, 220.0) != None
		Return True
	EndIf
	Return False
EndFunction

Function CheckExistingOutpostBuildings()
	Int st = GetStage()
	ObjectReference outpostRef = Alias_Outpost.GetRef()
	If !outpostRef || !outpostRef.Is3DLoaded()
		Return
	EndIf
	ResolveUpgradedProperties()
	If st == 70 && IsPlayerAtOutpost() && HasPlacedSolidStorageAtOutpost()
		PendingReturnBriefStage = 0
		CancelTimer(TimerReturnOutpostPoll)
		AdvanceToStage(75)
		Return
	EndIf
	If st == 80 && IsPlayerAtOutpost()
		If !bHasStructure
			If (FormAirlockSwitch02 && Game.FindClosestReferenceOfTypeFromRef(FormAirlockSwitch02, outpostRef, 220.0) != None) || (FormAirlockSwitch04 && Game.FindClosestReferenceOfTypeFromRef(FormAirlockSwitch04, outpostRef, 220.0) != None)
				bHasStructure = True
			EndIf
		EndIf
		If !bHasCrafting
			If FormWorkbenchIndustrial && Game.FindClosestReferenceOfTypeFromRef(FormWorkbenchIndustrial, outpostRef, 220.0) != None
				bHasCrafting = True
			EndIf
		EndIf
		If bHasStructure && bHasCrafting
			AdvanceToStage(100)
		EndIf
	EndIf
EndFunction

Event ReferenceAlias.OnWorkshopMode(ReferenceAlias akSource, Bool aStart)
	If aStart
		CheckExistingOutpostBuildings()
		CheckOutpostReturnBriefing(True)
		Int st = GetStage()
		If st == 50
			HelpFlycam.ShowAsHelpMessage("SEV_Flycam", 8.0, 0.0, 1, "WorkshopMenu")
		ElseIf st == 75
			HelpOutputLink.ShowAsHelpMessage("SEV_OutLink", 10.0, 0.0, 1, "WorkshopMenu")
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopFlyCam(ReferenceAlias akSourceAlias, Bool aStart)
	; Informativo unicamente; la etapa avanza al colocar objetos reales
EndEvent

Event ReferenceAlias.OnWorkshopObjectPlaced(ReferenceAlias akSource, ObjectReference akReference)
	If !akReference
		Return
	EndIf

	Int st = GetStage()
	If st < 50
		Return
	EndIf

	If IsOutpostStructureRef(akReference, st)
		bHasStructure = True
	EndIf
	If IsCraftingBenchRef(akReference)
		bHasCrafting = True
	EndIf

	If st == 50 && akReference.HasKeyword(KwdHarvesters)
		AdvanceToStage(60)
		Return
	EndIf

	If st == 60 && akReference.HasKeyword(KwdPower)
		AdvanceToStage(70)
		Return
	EndIf

	If st == 70 && IsSolidStorageRef(akReference)
		AdvanceToStage(75)
		Return
	EndIf

	If st == 80 && bHasStructure && bHasCrafting
		AdvanceToStage(100)
	EndIf
EndEvent

Event ReferenceAlias.OnOutpostItemPowerOn(ReferenceAlias akSource, ObjectReference akPoweredItem, ObjectReference akPowerGenerator)
	If GetStage() == 60
		AdvanceToStage(70)
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopOutputLink(ReferenceAlias akSourceAlias, ObjectReference akSource, ObjectReference akTarget)
	Int st = GetStage()
	If st == 75
		AdvanceToStage(80)
	ElseIf st == 70
		SetObjectiveCompleted(70, True)
		SetStage(75)
		SetObjectiveCompleted(75, True)
		AdvanceToStage(80)
	EndIf
EndEvent

Function ReplayCurrentStepVoice()
	If bReplayBusy || bIntroBusy || bWorkshopTalking || bOutpostBriefingBusy
		Return
	EndIf
	bReplayBusy = True
	ResolveUpgradedProperties()
	Actor vasco = GetVascoActor()
	Int st = GetStage()
	BringVascoCloseToPlayer(6.0)
	Utility.Wait(0.25)

	If st < 20
		If vasco && TopVascoIntro
			SpeakLine(vasco, TopVascoIntro, True)
			Utility.Wait(13.9)
		EndIf
		If vasco && TopVascoIntroB
			SpeakLine(vasco, TopVascoIntroB, True)
			Utility.Wait(5.1)
		EndIf
		If vasco && TopVascoIntroC
			SpeakLine(vasco, TopVascoIntroC, True)
		EndIf
	ElseIf st == 20
		SpeakLine(vasco, TopVascoDespegar, True)
	ElseIf st == 30
		SpeakLine(vasco, TopVascoOrbita, True)
	ElseIf st == 35
		SpeakLine(vasco, TopVascoEscaneado, True)
	ElseIf st == 40
		SpeakLine(vasco, TopVascoAterrizado, True)
	ElseIf st == 50
		If HasMaterialsForStage(50)
			SpeakLine(vasco, TopVascoExtractor, True)
		Else
			SpeakLine(vasco, TopVascoFaltaExt, True)
		EndIf
	ElseIf st == 60
		If HasMaterialsForStage(60)
			SpeakLine(vasco, TopVascoEnergia, True)
		Else
			SpeakLine(vasco, TopVascoFaltaPow, True)
		EndIf
	ElseIf st == 70
		If !HasMaterialsForStage(70) && GetTotalCount(ResAdaptiveFrame) < 3 && IsPlayerInLodgeBasement()
			bReplayBusy = False
			PlayLodgeWorkshopLesson()
			Return
		ElseIf !HasMaterialsForStage(70)
			SpeakLine(vasco, TopVascoFaltaMarcos, True)
		Else
			PlayStorageGuideLines(vasco, TopVascoAlmacenRegreso, 8.85)
		EndIf
	ElseIf st == 75
		SpeakLine(vasco, TopVascoEnlace, True)
	ElseIf st == 80
		SpeakLine(vasco, TopVascoRefugio, True)
	Else
		If vasco && TopVascoCompletado
			SpeakLine(vasco, TopVascoCompletado, True)
			Utility.Wait(11.0)
		EndIf
		If vasco && TopVascoCompletadoB
			SpeakLine(vasco, TopVascoCompletadoB, True)
		EndIf
	EndIf

	bReplayBusy = False
EndFunction

Function OpenTransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && act3.GetStage() >= 20
		act3.OpenAct3TransceiverMenu()
		Return
	EndIf
	ElSecretoDeVasco_Act2Controller act2 = GetAct2Controller()
	If act2 && act2.GetStage() >= 20
		act2.OpenAct2TransceiverMenu()
		Return
	EndIf
	If GetStage() == 10
		RepairAliases()
		SyncAllVascoIsolation()
		HandleVascoInteract()
		Return
	EndIf
	bMenuBusy = True
	bCloseTransceiverNow = False

	If GetStage() >= 100 && act2
		Message readyMsg = Game.GetFormFromFile(0x00000A31, "ElSecretoDeVasco.esm") as Message
		If readyMsg
			Bool bReadyLoop = True
			While bReadyLoop
				Int rbtn = readyMsg.Show()
				If rbtn == 0
					bReadyLoop = False
					bMenuBusy = False
					act2.StartAct2WithVasco()
					Return
				ElseIf rbtn == 1
					ShowCurrentStepDetail()
					If bCloseTransceiverNow
						bReadyLoop = False
					EndIf
				ElseIf rbtn == 2
					bReadyLoop = False
					bMenuBusy = False
					ReplayCurrentStepVoice()
					Return
				ElseIf rbtn == 3
					ShowSupplyCounts()
					If bCloseTransceiverNow
						bReadyLoop = False
					EndIf
				ElseIf rbtn == 4
					If OpenMaterialLookupSubmenu()
						bReadyLoop = False
						bMenuBusy = False
						PlayPendingMaterialVoice()
						Return
					ElseIf bCloseTransceiverNow
						bReadyLoop = False
					EndIf
				ElseIf rbtn == 5
					OpenRecipesSubmenu()
					If bCloseTransceiverNow
						bReadyLoop = False
					EndIf
				ElseIf rbtn == 6
					Actor vascoR = GetVascoActor()
					If vascoR
						vascoR.StopCombat()
					EndIf
					BringVascoCloseToPlayer(4.0)
					MsgVascoCalled.Show()
					bReadyLoop = False
				Else
					bReadyLoop = False
				EndIf
			EndWhile
			bMenuBusy = False
			Return
		EndIf
	EndIf

	Bool bLoop = True
	While bLoop
		Int btn = MsgTransceiverMenu.Show()
		If btn == 0
			ShowCurrentStepDetail()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 1
			bLoop = False
			bMenuBusy = False
			ReplayCurrentStepVoice()
			Return
		ElseIf btn == 2
			ShowSupplyCounts()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 3
			If OpenMaterialLookupSubmenu()
				bLoop = False
				bMenuBusy = False
				PlayPendingMaterialVoice()
				Return
			ElseIf bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 4
			OpenRecipesSubmenu()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 5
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

Bool Function OpenMaterialLookupSubmenu()
	bCloseTransceiverNow = False
	Message menuMsg = Game.GetFormFromFile(0x00000A45, "ElSecretoDeVasco.esm") as Message
	If !menuMsg
		Return False
	EndIf
	Message guideFeAl = Game.GetFormFromFile(0x00000A46, "ElSecretoDeVasco.esm") as Message
	Message guideMfg = Game.GetFormFromFile(0x00000A47, "ElSecretoDeVasco.esm") as Message
	Message guideMetals = Game.GetFormFromFile(0x00000A48, "ElSecretoDeVasco.esm") as Message
	Message guideRare = Game.GetFormFromFile(0x00000A49, "ElSecretoDeVasco.esm") as Message
	Topic topFeAl = Game.GetFormFromFile(0x00000A63, "ElSecretoDeVasco.esm") as Topic
	Topic topMfg = Game.GetFormFromFile(0x00000A64, "ElSecretoDeVasco.esm") as Topic
	Topic topMetals = Game.GetFormFromFile(0x00000A65, "ElSecretoDeVasco.esm") as Topic
	Topic topRare = Game.GetFormFromFile(0x00000A66, "ElSecretoDeVasco.esm") as Topic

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
	Actor vasco = GetVascoActor()
	BringVascoCloseToPlayer(6.0)
	Utility.Wait(0.25)
	SpeakLine(vasco, t, True)
	bReplayBusy = False
EndFunction

Function ShowCurrentStepDetail()
	Int st = GetStage()
	Int btn = 1
	If st < 20
		btn = MsgStep10Detail.Show()
	ElseIf st == 20
		btn = MsgStep20Detail.Show()
	ElseIf st == 30
		btn = MsgStep30Detail.Show()
	ElseIf st == 35
		btn = MsgStep35Detail.Show()
	ElseIf st == 40
		btn = MsgStep40Detail.Show()
	ElseIf st == 50
		btn = MsgStep50Detail.Show()
	ElseIf st == 60
		btn = MsgStep60Detail.Show()
	ElseIf st == 70
		btn = MsgStep70Detail.Show()
	ElseIf st == 75
		btn = MsgStep75Detail.Show()
	ElseIf st == 80
		btn = MsgStep80Detail.Show()
	Else
		btn = MsgAct1Complete.Show()
	EndIf
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Function ShowSupplyCounts()
	Int btn = MsgSupplyCheck.Show( \
		GetTotalCount(ResLead) as Float, \
		GetTotalCount(ResIron) as Float, \
		GetTotalCount(ResAluminum) as Float, \
		GetTotalCount(ResAdaptiveFrame) as Float, \
		GetTotalCount(ResCopper) as Float, \
		GetTotalCount(ResBeryllium) as Float, \
		GetTotalCount(ResTungsten) as Float, \
		GetTotalCount(ResSealant) as Float \
	)
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Function OpenRecipesSubmenu()
	Bool bSub = True
	While bSub
		Int btn = MsgRecipeMenu.Show()
		Int leafBtn = 1
		If btn == 0
			leafBtn = MsgRecipeMarcos.Show()
		ElseIf btn == 1
			leafBtn = MsgRecipeExtractor.Show()
		ElseIf btn == 2
			leafBtn = MsgRecipeEnergia.Show()
		ElseIf btn == 3
			leafBtn = MsgRecipeRefugio.Show()
		Else
			If btn == 5
				bCloseTransceiverNow = True
			EndIf
			bSub = False
		EndIf
		If bSub && leafBtn == 0
			bCloseTransceiverNow = True
			bSub = False
		EndIf
	EndWhile
EndFunction
