Scriptname ElSecretoDeVasco_Act2Controller extends Quest
{Controlador principal Acto II de El secreto de Vasco (Capa 02: La Linea de Suministro - Kurtz Aluminio -> Enlace de carga -> Zamka Hierro + Fabricador de Marcos Dinamicos + Almacen de mercancias).}

Group Act1AndAliases
	Quest Property Act1Quest Auto Mandatory
	ReferenceAlias Property Alias_Vasco Auto Mandatory
	ReferenceAlias Property Alias_PlayerShip Auto Mandatory
	ReferenceAlias Property Alias_VascoFollow Auto Mandatory
	ReferenceAlias Property Alias_KurtzOutpost Auto Mandatory
	ReferenceAlias Property Alias_ZamkaOutpost Auto Mandatory
EndGroup

Group VanillaSystems
	Quest Property CrewVascoQuest Auto Mandatory
	Quest Property SQCompanions Auto Mandatory
	Quest Property SQCrew Auto Mandatory
	Quest Property SQOutpostCargoLink Auto Mandatory
	ActorValue Property AVLockedIn Auto Mandatory
	ActorValue Property AVCarryWeight Auto Mandatory
	ActorValue Property AVHarvesterRateMult Auto Mandatory
EndGroup

Group Items
	MiscObject Property ItemCredits Auto Mandatory
	MiscObject Property ResIron Auto Mandatory
	MiscObject Property ResAluminum Auto Mandatory
	MiscObject Property ResBeryllium Auto Mandatory
	MiscObject Property ResTungsten Auto Mandatory
	MiscObject Property ResSealant Auto Mandatory
	MiscObject Property ResAdaptiveFrame Auto Mandatory
	MiscObject Property ResZeroWire Auto Mandatory
	MiscObject Property ResTitanium Auto Mandatory
EndGroup

Group Locations
	Location Property LocKurtz Auto Mandatory
	Location Property LocKurtzSurface Auto Mandatory
	Location Property LocKurtzOrbit Auto Mandatory
	Location Property LocZamka Auto Mandatory
	Location Property LocZamkaSurface Auto Mandatory
	Location Property LocZamkaOrbit Auto Mandatory
EndGroup

Group VascoA2Topics
	Topic Property TopVascoA2Intro Auto Mandatory
	Topic Property TopVascoA2Plan Auto Mandatory
	Topic Property TopVascoA2ViajeKurtz Auto Mandatory
	Topic Property TopVascoA2KurtzOrbita Auto Mandatory
	Topic Property TopVascoA2KurtzAterrizado Auto Mandatory
	Topic Property TopVascoA2KurtzExtraccion Auto Mandatory
	Topic Property TopVascoA2CargoLinkIntro Auto Mandatory
	Topic Property TopVascoA2CargoLinkCajas Auto Mandatory
	Topic Property TopVascoA2ViajeZamka Auto Mandatory
	Topic Property TopVascoA2ZamkaOrbita Auto Mandatory
	Topic Property TopVascoA2ZamkaAterrizado Auto Mandatory
	Topic Property TopVascoA2ZamkaBase Auto Mandatory
	Topic Property TopVascoA2ConectarRuta Auto Mandatory
	Topic Property TopVascoA2FabricadorIntro Auto Mandatory
	Topic Property TopVascoA2FabricadorEnlaces Auto Mandatory
	Topic Property TopVascoA2ProduccionEspera Auto Mandatory
	Topic Property TopVascoA2CompletadoA Auto Mandatory
	Topic Property TopVascoA2AdelantoA3 Auto Mandatory
EndGroup

Group PlayerA2Topics
	Topic Property TopPlayerA2Acepta Auto Mandatory
	Topic Property TopPlayerA2Completado Auto Mandatory
EndGroup

Group Act2Messages
	Message Property MsgAct2OfferMenu Auto Mandatory
	Message Property MsgAct2TransceiverMenu Auto Mandatory
	Message Property MsgAct2Step20Detail Auto Mandatory
	Message Property MsgAct2Step30Detail Auto Mandatory
	Message Property MsgAct2Step40Detail Auto Mandatory
	Message Property MsgAct2Step50Detail Auto Mandatory
	Message Property MsgAct2Step60Detail Auto Mandatory
	Message Property MsgAct2Step70Detail Auto Mandatory
	Message Property MsgAct2Step80Detail Auto Mandatory
	Message Property MsgAct2Step90Detail Auto Mandatory
	Message Property MsgAct2Step100Detail Auto Mandatory
	Message Property MsgAct2Step110Detail Auto Mandatory
	Message Property MsgAct2Step115Detail Auto Mandatory
	Message Property MsgAct2Complete Auto Mandatory
	Message Property MsgAct2SupplyCheck Auto Mandatory
	Message Property MsgAct2RecipeMenu Auto Mandatory
	Message Property MsgAct2RecipeCargoLink Auto Mandatory
	Message Property MsgAct2RecipeBuilder Auto Mandatory
	Message Property MsgAct2RecipeWarehouse Auto Mandatory
	Message Property MsgAct2RecipeExotic Auto Mandatory
	Message Property MsgOtherCompanionLocked Auto Mandatory
	Message Property MsgVascoCalled Auto Mandatory
	Topic Property TopVascoBloqueoOtro Auto Mandatory
EndGroup

Bool bMenuBusy = False
Bool bCloseTransceiverNow = False
Bool bPendingSkillLesson = False
Bool bIntroBusy = False
Bool bAdvancingStage = False
Bool bReplayBusy = False
Bool bSpeechBusy = False
Topic LastSpokenTopic = None
Float LastSpokenTime = 0.0
Bool bAct2RewardGranted = False
Bool bLegacyCarryWeightMigrated = False
Bool bAnnouncedZamkaOrbit = False
Bool bKurtzHasExtractor = False
Bool bKurtzHasPower = False
Bool bKurtzHasStorage = False
Bool bKurtzLinkedStorage = False
Bool bKurtzHasCargoLink = False
Bool bZamkaHasExtractor = False
Bool bZamkaHasPower = False
Bool bZamkaHasStorage = False
Bool bZamkaHasCargoLink = False
Bool bZamkaHasBuilder = False
Bool bZamkaHasWarehouse = False
Bool bZamkaLinkedToWarehouse = False
Bool bInWorkshopMode = False
Int iZamkaLinksIn110 = 0
SpaceshipReference LastRegisteredShip = None

Int TimerProdPoll = 40

Form FormStorageSolidSm = None
Form FormStorageSolidMed = None
Form FormStorageSolidLarge = None
Form FormWarehouseSm = None
Form FormWarehouseMed = None
Form FormWarehouseLarge = None
Form FormCargoLinkOut = None
Form FormCargoLinkIn = None
Form FormCargoLinkMarker = None
Form FormBuilderAdaptiveFrame = None
Keyword KwdHarvesters = None
Keyword KwdPower = None
Keyword KwdOutpostPowerObj = None
Keyword KwdCargoLinkTutorial = None
Keyword KwdCargoLink = None
Keyword KwdBuilders = None
Form FormOutpostBeacon = None
Form FormHarvesterIronSm = None
Form FormHarvesterIronMed = None
Form FormHarvesterIronLg = None
Form FormCargoLinkMarkerFueled = None
Form FormCargoLinkInInter = None
Form FormCargoLinkOutInter = None
Form FormCargoLinkInLegacy = None
Form FormCargoLinkOutLegacy = None
Form FormTransferContainer = None
Keyword KwdLinkCargoActive = None
Keyword KwdLinkCargoShip = None
Keyword KwdLinkCargoIn = None
Keyword KwdLinkCargoOut = None
Keyword KwdCargoLinkFueled = None
Keyword KwdProductionHalted = None
Topic PendingMatVoiceTopic = None
Bool bWaitingSupply = False
Int PausedSupplyStage = 0
Int PendingReturnBriefStage = 0
Int PendingPostWorkshopBriefStage = 0
Int TimerSupplyPoll = 41
Int TimerReturnOutpostPoll = 42
Form ResCopperRuntime = None
Form ResSilverRuntime = None
Form FormWorkbenchIndustrial = None
Quest SupplyQuest = None
Bool bWaitingResearch = False
Bool bWaitingSkill = False
Bool bWaitingResearchSupply = False
Bool bExplainedLodgeResearch = False
Bool bBriefedStep110Split = False
Bool bHealed112MissingBuilder = False
Bool bPowerAlertActive = False
ActorValue AVPowerGenerated = None
ActorValue AVPowerRequired = None
Int TimerResearchPoll = 43
Int TimerShortageCheck = 44
Int TimerVascoVoiceEscort = 45
Bool bEvaluatingSupply = False
Quest ResearchQuest = None
Quest AcademyQuest = None
ResearchProject ProjManufacturing1 = None
Perk PerkOutpostEngineering = None
ObjectReference LodgeResearchRef = None
Int iStage115StallTicks = 0
Int iLastReportedFault = 0
Bool bAutoDiagShownOnce = False
Bool bZamkaLinkSolidToBuilder = False
Bool bZamkaLinkCargoInToBuilder = False
Bool bZamkaLinkBuilderToWarehouse = False
Float fDiagPowGen = 0.0
Float fDiagPowReq = 0.0
Int iDiagDamaged = 0
Int iDiagHarvStopped = 0
Int iDiagBldStopped = 0
Int iDiagIronHarv = 0
Int iDiagTotalHarv = 0
Int iDiagHarvFe = 0
Int iDiagSolidFe = 0
Float fDiagSolidWeight = 0.0
Int iDiagCargoOutFe = 0
Int iDiagTransferFe = 0
Int iDiagCargoPaired = 0
Int iDiagCargoFueledStalled = 0
Int iDiagKurtzOutAl = 0
Int iDiagKurtzInAl = 0
Int iDiagShipAl = 0
Int iDiagCargoInAl = 0
Int iDiagBldAl = 0
Int iDiagBldFe = 0
Int iDiagFramesOut = 0
Int iDiagFramesEscaped = 0

Event OnInit()
	RegisterEvents()
	SyncAct2State()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	bInWorkshopMode = False
	bMenuBusy = False
	bIntroBusy = False
	bSpeechBusy = False
	LastSpokenTopic = None
	LastSpokenTime = 0.0
	bPendingSkillLesson = False
	bPowerAlertActive = False
	iStage115StallTicks = 0
	iLastReportedFault = 0
	bAutoDiagShownOnce = False
	Actor vSafe = GetVascoActor()
	If vSafe
		vSafe.SetRestrained(False)
		vSafe.ClearLookAt()
		vSafe.EvaluatePackage(True)
	EndIf
	RegisterEvents()
	MigrateAcademyAliasesIfNeeded()
	If GetStage() >= 120 && !IsCompleted()
		CompleteQuest()
	EndIf
	If bAct2RewardGranted && !bLegacyCarryWeightMigrated
		GrantOrMigrateAct2CarryBonus(True)
	EndIf
	SyncAct2State()
EndEvent

Function MigrateAcademyAliasesIfNeeded()
	ResolveRuntimeForms()
	If !AcademyQuest
		Return
	EndIf
	ElSecretoDeVasco_AcademyController acad = AcademyQuest as ElSecretoDeVasco_AcademyController
	If !acad || !acad.NeedsAliasMigration()
		Return
	EndIf
	Int[] snap = acad.ExportMigrationState()
	acad.Stop()
	Int waitStop = 0
	While acad.IsRunning() && waitStop < 20
		Utility.Wait(0.1)
		waitStop += 1
	EndWhile
	acad.Reset()
	acad.Start()
	Int waitStart = 0
	While !acad.IsRunning() && waitStart < 20
		Utility.Wait(0.1)
		waitStart += 1
	EndWhile
	acad.RestoreMigrationState(snap)
EndFunction

Function ResolveRuntimeForms()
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
	If !FormCargoLinkOut
		FormCargoLinkOut = Game.GetFormFromFile(0x00219171, "Starfield.esm")
	EndIf
	If !FormCargoLinkIn
		FormCargoLinkIn = Game.GetFormFromFile(0x00219173, "Starfield.esm")
	EndIf
	If !FormCargoLinkMarker
		FormCargoLinkMarker = Game.GetFormFromFile(0x002A6C3F, "Starfield.esm")
	EndIf
	If !FormBuilderAdaptiveFrame
		FormBuilderAdaptiveFrame = Game.GetFormFromFile(0x0027319F, "Starfield.esm")
	EndIf
	If !KwdCargoLinkTutorial
		KwdCargoLinkTutorial = Game.GetFormFromFile(0x001E9B9C, "Starfield.esm") as Keyword
	EndIf
	If !KwdCargoLink
		KwdCargoLink = Game.GetFormFromFile(0x00255C9C, "Starfield.esm") as Keyword
	EndIf
	If !KwdBuilders
		KwdBuilders = Game.GetFormFromFile(0x002731A0, "Starfield.esm") as Keyword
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
	If !FormOutpostBeacon
		FormOutpostBeacon = Game.GetFormFromFile(0x002C60E9, "Starfield.esm")
	EndIf
	If !ResCopperRuntime
		ResCopperRuntime = Game.GetFormFromFile(0x000057CF, "Starfield.esm")
	EndIf
	If !ResSilverRuntime
		ResSilverRuntime = Game.GetFormFromFile(0x0000556A, "Starfield.esm")
	EndIf
	If !FormWorkbenchIndustrial
		FormWorkbenchIndustrial = Game.GetFormFromFile(0x001F50AD, "Starfield.esm")
	EndIf
	If !SupplyQuest
		SupplyQuest = Game.GetFormFromFile(0x00000822, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !ResearchQuest
		ResearchQuest = Game.GetFormFromFile(0x00000823, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !AcademyQuest
		AcademyQuest = Game.GetFormFromFile(0x00000824, "ElSecretoDeVasco.esm") as Quest
	EndIf
	If !ProjManufacturing1
		ProjManufacturing1 = Game.GetFormFromFile(0x00389F11, "Starfield.esm") as ResearchProject
	EndIf
	If !PerkOutpostEngineering
		PerkOutpostEngineering = Game.GetFormFromFile(0x002C59E0, "Starfield.esm") as Perk
	EndIf
	If !LodgeResearchRef
		LodgeResearchRef = Game.GetFormFromFile(0x00110FB4, "Starfield.esm") as ObjectReference
	EndIf
	If !AVPowerGenerated
		AVPowerGenerated = Game.GetFormFromFile(0x0000032E, "Starfield.esm") as ActorValue
	EndIf
	If !AVPowerRequired
		AVPowerRequired = Game.GetFormFromFile(0x00000330, "Starfield.esm") as ActorValue
	EndIf
	If !FormHarvesterIronSm
		FormHarvesterIronSm = Game.GetFormFromFile(0x0005EF19, "Starfield.esm")
	EndIf
	If !FormHarvesterIronMed
		FormHarvesterIronMed = Game.GetFormFromFile(0x0020A062, "Starfield.esm")
	EndIf
	If !FormHarvesterIronLg
		FormHarvesterIronLg = Game.GetFormFromFile(0x0020A04A, "Starfield.esm")
	EndIf
	If !FormCargoLinkMarkerFueled
		FormCargoLinkMarkerFueled = Game.GetFormFromFile(0x00219523, "Starfield.esm")
	EndIf
	If !FormCargoLinkInInter
		FormCargoLinkInInter = Game.GetFormFromFile(0x00100B62, "Starfield.esm")
	EndIf
	If !FormCargoLinkOutInter
		FormCargoLinkOutInter = Game.GetFormFromFile(0x00100B63, "Starfield.esm")
	EndIf
	If !FormCargoLinkInLegacy
		FormCargoLinkInLegacy = Game.GetFormFromFile(0x002A6C3B, "Starfield.esm")
	EndIf
	If !FormCargoLinkOutLegacy
		FormCargoLinkOutLegacy = Game.GetFormFromFile(0x002A6C3A, "Starfield.esm")
	EndIf
	If !FormTransferContainer
		FormTransferContainer = Game.GetFormFromFile(0x002CE194, "Starfield.esm")
	EndIf
	If !KwdLinkCargoActive
		KwdLinkCargoActive = Game.GetFormFromFile(0x00255CC8, "Starfield.esm") as Keyword
	EndIf
	If !KwdLinkCargoShip
		KwdLinkCargoShip = Game.GetFormFromFile(0x00255CC7, "Starfield.esm") as Keyword
	EndIf
	If !KwdLinkCargoIn
		KwdLinkCargoIn = Game.GetFormFromFile(0x002A6C46, "Starfield.esm") as Keyword
	EndIf
	If !KwdLinkCargoOut
		KwdLinkCargoOut = Game.GetFormFromFile(0x002A6C45, "Starfield.esm") as Keyword
	EndIf
	If !KwdCargoLinkFueled
		KwdCargoLinkFueled = Game.GetFormFromFile(0x00216F84, "Starfield.esm") as Keyword
	EndIf
	If !KwdProductionHalted
		KwdProductionHalted = Game.GetFormFromFile(0x00061AE7, "Starfield.esm") as Keyword
	EndIf
EndFunction

Function RegisterEvents()
	Actor p = Game.GetPlayer()
	If p
		RegisterForRemoteEvent(p, "OnPlayerLoadGame")
		RegisterForRemoteEvent(p, "OnHomeShipSet")
		RegisterForRemoteEvent(p, "OnItemAdded")
		RegisterForRemoteEvent(p, "OnItemRemoved")
		AddInventoryEventFilter(None)
		RegisterForRemoteEvent(p, "OnPlayerCompleteResearch")
		RegisterForRemoteEvent(p, "OnLocationChange")
		RegisterForRemoteEvent(p, "OnExitShipInterior")
		RegisterForRemoteEvent(p, "OnOutpostPlaced")
	EndIf
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnWorkshopMode")
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnWorkshopObjectPlaced")
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnWorkshopObjectRemoved")
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnWorkshopOutputLink")
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnOutpostItemPowerOn")
	RegisterForRemoteEvent(Alias_KurtzOutpost, "OnOutpostItemPowerOff")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnWorkshopMode")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnWorkshopObjectPlaced")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnWorkshopObjectRemoved")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnWorkshopOutputLink")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnOutpostItemPowerOn")
	RegisterForRemoteEvent(Alias_ZamkaOutpost, "OnOutpostItemPowerOff")
	SQ_OutpostCargoLinkScript sqCL = SQOutpostCargoLink as SQ_OutpostCargoLinkScript
	If sqCL
		RegisterForCustomEvent(sqCL, "SQ_OutpostCargoLinkChanged")
	EndIf
	RegisterShipEvents(Game.GetPlayerHomeSpaceShip())
EndFunction

Function RegisterShipEvents(SpaceshipReference akShip)
	If LastRegisteredShip && LastRegisteredShip != akShip
		UnregisterForRemoteEvent(LastRegisteredShip, "OnLocationChange")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnItemAdded")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnItemRemoved")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipScan")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipLanding")
	EndIf
	LastRegisteredShip = akShip
	If akShip
		Alias_PlayerShip.ForceRefTo(akShip)
		RegisterForRemoteEvent(akShip, "OnLocationChange")
		RegisterForRemoteEvent(akShip, "OnItemAdded")
		RegisterForRemoteEvent(akShip, "OnItemRemoved")
		RegisterForRemoteEvent(akShip, "OnShipScan")
		RegisterForRemoteEvent(akShip, "OnShipLanding")
	EndIf
EndFunction

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterShipEvents(akShip)
EndEvent

Actor Function GetVascoActor()
	Return Alias_Vasco.GetActorReference()
EndFunction

ElSecretoDeVasco_QuestController Function GetMainController()
	Return Act1Quest as ElSecretoDeVasco_QuestController
EndFunction

Bool Function IsAct2IntroBusy()
	Return bIntroBusy
EndFunction

Function SyncVascoFollowAlias()
	ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
	If mainCtrl
		mainCtrl.SyncAllVascoIsolation()
	EndIf
EndFunction

Function SyncAct2State()
	ResolveRuntimeForms()
	SyncVascoFollowAlias()
	SpaceshipReference homeShip = Game.GetPlayerHomeSpaceShip()
	If homeShip
		Alias_PlayerShip.ForceRefTo(homeShip)
	EndIf
	Int st = GetStage()
	If st >= 20 && st < 120
		SyncVascoFollowAlias()
		If st == 110 && !IsManufacturing1Researched()
			If !HasOutpostEngineeringSkill()
				bWaitingResearch = True
				bWaitingSkill = True
				If IsObjectiveDisplayed(110)
					SetObjectiveDisplayed(110, False)
				EndIf
				Self.SetActive(False)
				ClearAct2SupplyMission()
				If ResearchQuest
					ResearchQuest.SetObjectiveDisplayed(5, False)
					ResearchQuest.SetObjectiveDisplayed(10, False)
					ResearchQuest.SetObjectiveDisplayed(20, False)
					ResearchQuest.SetObjectiveDisplayed(21, False)
					ResearchQuest.SetObjectiveDisplayed(22, False)
					ResearchQuest.SetActive(False)
				EndIf
				ElSecretoDeVasco_AcademyController acad = GetAcademyController()
				If acad
					acad.StartAcademySubbranch()
				EndIf
				StartTimer(2.0, TimerResearchPoll)
			ElseIf !bWaitingResearch || bWaitingSkill
				ActivateAct2ResearchMission(True, !bWaitingResearch)
			ElseIf bWaitingResearchSupply
				CheckAct2ResearchResolved()
				If bWaitingResearchSupply
					ActivateResearchSupplySubbranch(False, False)
				EndIf
			ElseIf !HasMaterialsForResearch1()
				ActivateResearchSupplySubbranch(True, True)
			Else
				StartTimer(2.0, TimerResearchPoll)
				CheckLodgeResearchArrival()
			EndIf
		ElseIf st == 110 && bWaitingResearch && IsManufacturing1Researched()
			CheckAct2ResearchResolved()
		ElseIf st == 50 || st == 60 || st == 90 || st == 110 || st == 112
			If st >= 90
				ObjectReference zRefSync = Alias_ZamkaOutpost.GetRef()
				SyncOutpostBuildFlags(zRefSync, False)
				If st == 110 && bZamkaHasBuilder
					AdvanceToStage(112)
					Return
				ElseIf st == 112
					If zRefSync && zRefSync.Is3DLoaded() && !bZamkaHasBuilder
						bHealed112MissingBuilder = True
						If IsObjectiveDisplayed(112)
							SetObjectiveDisplayed(112, False)
						EndIf
						SetObjectiveCompleted(110, False)
						If !HasMaterialsForAct2Stage(110)
							ActivateAct2SupplyMission(110, True, True)
						Else
							SetObjectiveDisplayed(110, True, True)
							Self.SetActive(True)
							If !bBriefedStep110Split && IsPlayerAtAct2Outpost(110)
								bBriefedStep110Split = True
								PlayAct2StageBriefing(110)
							EndIf
						EndIf
						Return
					ElseIf bZamkaHasWarehouse
						bHealed112MissingBuilder = False
						AdvanceToStage(114)
						Return
					EndIf
				EndIf
			EndIf
			If bWaitingSupply
				CheckAct2SupplyResolved()
				If bWaitingSupply
					StartTimer(2.0, TimerSupplyPoll)
				EndIf
			ElseIf !HasMaterialsForAct2Stage(st)
				ActivateAct2SupplyMission(st, True, True)
			Else
				If !IsObjectiveDisplayed(st) && !IsObjectiveCompleted(st)
					SetObjectiveDisplayed(st, True, True)
				EndIf
				Self.SetActive(True)
				If st == 110 && !bBriefedStep110Split && IsPlayerAtAct2Outpost(110)
					bBriefedStep110Split = True
					PlayAct2StageBriefing(110)
				EndIf
			EndIf
		Else
			If !IsObjectiveDisplayed(st) && !IsObjectiveCompleted(st)
				SetObjectiveDisplayed(st, True, True)
			EndIf
			If st == 114
				Self.SetActive(True)
			ElseIf st == 115
				StartTimer(2.5, TimerProdPoll)
				CheckOutpostPowerHealth(Alias_ZamkaOutpost.GetRef(), True)
			EndIf
		EndIf
		If PendingReturnBriefStage > 0
			CheckAct2OutpostReturnBriefing(False)
			If PendingReturnBriefStage > 0
				StartTimer(2.0, TimerReturnOutpostPoll)
			EndIf
		EndIf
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

Function BringVascoCloseToPlayer(Float afMaxDist = 5.0)
	Actor p = Game.GetPlayer()
	Actor vasco = GetVascoActor()
	If !p || !vasco || p.IsInSpace()
		Return
	EndIf
	If bInWorkshopMode
		vasco.EvaluatePackage()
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
		If abInHead && !bInWorkshopMode && p && !inSpace && !p.IsInInterior()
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

Bool Function WaitForVascoLineInStage(Actor akVasco, Int aiExpectedStage, Float afMaxSec)
	Int ticks = 0
	Int initTicks = 4
	While ticks < initTicks && GetStage() == aiExpectedStage
		Utility.Wait(0.25)
		ticks += 1
	EndWhile
	If GetStage() != aiExpectedStage
		Return False
	EndIf
	Actor p = Game.GetPlayer()
	Int maxTicks = (afMaxSec / 0.25) as Int
	While ((akVasco && akVasco.IsTalking()) || (p && p.IsTalking())) && ticks < maxTicks && GetStage() == aiExpectedStage
		Utility.Wait(0.25)
		ticks += 1
	EndWhile
	Return GetStage() == aiExpectedStage
EndFunction

Function HandleVascoPostAct1Interact()
	If bMenuBusy || bIntroBusy || !Act1Quest || Act1Quest.GetStage() < 100 || GetStage() >= 20
		Return
	EndIf
	Actor vasco = GetVascoActor()
	If !vasco
		Return
	EndIf

	bMenuBusy = True
	Int btn = MsgAct2OfferMenu.Show()
	If btn == 0
		If HasOtherLockedCompanionConflict()
			MsgOtherCompanionLocked.Show()
			SpeakLine(vasco, TopVascoBloqueoOtro, True)
		Else
			bMenuBusy = False
			StartAct2WithVasco()
			Return
		EndIf
	ElseIf btn == 1
		bMenuBusy = False
		ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
		If mainCtrl
			mainCtrl.RunExplicitVanillaDialogue(vasco)
		EndIf
		Return
	EndIf
	bMenuBusy = False
EndFunction

Function StartAct2WithVasco()
	If bIntroBusy || GetStage() >= 20
		Return
	EndIf
	If !Act1Quest || Act1Quest.GetStage() < 100
		Return
	EndIf
	If HasOtherLockedCompanionConflict()
		MsgOtherCompanionLocked.Show()
		SpeakLine(GetVascoActor(), TopVascoBloqueoOtro, True)
		Return
	EndIf

	bIntroBusy = True
	ResolveRuntimeForms()
	Actor vasco = GetVascoActor()
	ElSecretoDeVasco_QuestController mainCtrl = GetMainController()
	If vasco
		If mainCtrl
			mainCtrl.ApplyVascoMissionSilence(True, True, True)
		Else
			vasco.BlockActivation(True, False)
		EndIf
		Alias_VascoFollow.ForceRefTo(vasco)
		vasco.EvaluatePackage(True)
		Int wt = 0
		While vasco.IsTalking() && wt < 12
			Utility.Wait(0.25)
			wt += 1
		EndWhile
	EndIf

	Message.ClearHelpMessages()
	SetStage(20)
	SetObjectiveDisplayed(20, True, True)

	If vasco && TopVascoA2Intro
		SpeakLine(vasco, TopVascoA2Intro, True)
		Utility.Wait(9.55)
		If TopVascoA2Plan
			SpeakLine(vasco, TopVascoA2Plan, True)
			Utility.Wait(11.55)
		EndIf
	EndIf

	Actor p = Game.GetPlayer()
	If p && TopPlayerA2Acepta
		p.Say(TopPlayerA2Acepta, None, True)
		Utility.Wait(6.5)
	EndIf

	SyncVascoFollowAlias()

	If vasco && TopVascoA2ViajeKurtz
		SpeakLine(vasco, TopVascoA2ViajeKurtz, True)
	EndIf

	CheckLocationProgression()
	bIntroBusy = False
EndFunction

Bool Function IsPlayerOrShipInLocation(Location akLoc)
	If !akLoc
		Return False
	EndIf
	Actor p = Game.GetPlayer()
	If p && p.IsInLocation(akLoc)
		Return True
	EndIf
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If ship && ship.IsInLocation(akLoc)
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsPlayerLandedOn(Location akPlanetLoc, Location akSurfaceLoc)
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !p || !ship || p.IsInSpace() || ship.IsInSpace() || !ship.IsLanded()
		Return False
	EndIf
	Return IsPlayerOrShipInLocation(akSurfaceLoc) || IsPlayerOrShipInLocation(akPlanetLoc)
EndFunction

Bool Function IsPlayerInOrbitOf(Location akOrbitLoc, Location akPlanetLoc)
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !p || !ship
		Return False
	EndIf
	If !p.IsInSpace() && !ship.IsInSpace()
		Return False
	EndIf
	Return IsPlayerOrShipInLocation(akOrbitLoc) || IsPlayerOrShipInLocation(akPlanetLoc)
EndFunction

Function CheckLocationProgression()
	Int st = GetStage()
	If st < 20 || st >= 120
		Return
	EndIf
	If st == 20
		If IsPlayerLandedOn(LocKurtz, LocKurtzSurface)
			SetObjectiveCompleted(20, True)
			SetStage(30)
			SetObjectiveCompleted(30, True)
			AdvanceToStage(40)
		ElseIf IsPlayerInOrbitOf(LocKurtzOrbit, LocKurtz)
			AdvanceToStage(30)
		EndIf
	ElseIf st == 30
		If IsPlayerLandedOn(LocKurtz, LocKurtzSurface)
			AdvanceToStage(40)
		EndIf
	ElseIf st == 70
		If IsPlayerLandedOn(LocZamka, LocZamkaSurface)
			AdvanceToStage(80)
		ElseIf !bAnnouncedZamkaOrbit && IsPlayerInOrbitOf(LocZamkaOrbit, LocZamka)
			bAnnouncedZamkaOrbit = True
			SpeakLine(GetVascoActor(), TopVascoA2ZamkaOrbita, True)
		EndIf
	EndIf
EndFunction

Bool Function IsOutpostBeaconRef(ObjectReference akRef)
	ResolveRuntimeForms()
	Return akRef != None && FormOutpostBeacon != None && akRef.GetBaseObject() == FormOutpostBeacon
EndFunction

Bool Function HasNonBeaconRefWithKeyword(ObjectReference akOutpost, Keyword akKwd)
	If !akOutpost || !akOutpost.Is3DLoaded() || !akKwd
		Return False
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 220.0)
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

Bool Function IsHarvesterRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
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

Bool Function IsSolidStorageRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (FormStorageSolidSm && b == FormStorageSolidSm) || (FormStorageSolidMed && b == FormStorageSolidMed) || (FormStorageSolidLarge && b == FormStorageSolidLarge)
EndFunction

Bool Function IsWarehouseRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (FormWarehouseSm && b == FormWarehouseSm) || (FormWarehouseMed && b == FormWarehouseMed) || (FormWarehouseLarge && b == FormWarehouseLarge)
EndFunction

Bool Function IsCargoLinkRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormCargoLinkMarker && b == FormCargoLinkMarker) \
		|| (FormCargoLinkMarkerFueled && b == FormCargoLinkMarkerFueled) \
		|| (FormCargoLinkOut && b == FormCargoLinkOut) \
		|| (FormCargoLinkIn && b == FormCargoLinkIn) \
		|| (FormCargoLinkOutInter && b == FormCargoLinkOutInter) \
		|| (FormCargoLinkInInter && b == FormCargoLinkInInter) \
		|| (FormCargoLinkOutLegacy && b == FormCargoLinkOutLegacy) \
		|| (FormCargoLinkInLegacy && b == FormCargoLinkInLegacy)
		Return True
	EndIf
	Return (KwdCargoLink && akRef.HasKeyword(KwdCargoLink)) || (KwdCargoLinkTutorial && akRef.HasKeyword(KwdCargoLinkTutorial))
EndFunction

Bool Function IsCargoLinkInRef(ObjectReference akRef, ObjectReference akOutpost = None)
	ResolveRuntimeForms()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormCargoLinkIn && b == FormCargoLinkIn) \
		|| (FormCargoLinkInInter && b == FormCargoLinkInInter) \
		|| (FormCargoLinkInLegacy && b == FormCargoLinkInLegacy)
		Return True
	EndIf
	If akOutpost
		ObjectReference marker = FindZamkaCargoMarker(akOutpost)
		If marker && GetCargoInBox(marker, akOutpost) == akRef
			Return True
		EndIf
	EndIf
	Return False
EndFunction

Bool Function IsCargoLinkOutRef(ObjectReference akRef, ObjectReference akOutpost = None)
	ResolveRuntimeForms()
	If !akRef
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	If (FormCargoLinkOut && b == FormCargoLinkOut) \
		|| (FormCargoLinkOutInter && b == FormCargoLinkOutInter) \
		|| (FormCargoLinkOutLegacy && b == FormCargoLinkOutLegacy)
		Return True
	EndIf
	If akOutpost
		ObjectReference marker = FindZamkaCargoMarker(akOutpost)
		If marker && GetCargoOutBox(marker, akOutpost) == akRef
			Return True
		EndIf
	EndIf
	Return False
EndFunction

Bool Function IsBuilderRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || IsOutpostBeaconRef(akRef)
		Return False
	EndIf
	Form b = akRef.GetBaseObject()
	Return (FormBuilderAdaptiveFrame && b == FormBuilderAdaptiveFrame) || (KwdBuilders && akRef.HasKeyword(KwdBuilders))
EndFunction

Bool Function HasHarvesterAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdHarvesters)
EndFunction

Bool Function HasPowerAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdOutpostPowerObj) || HasNonBeaconRefWithKeyword(akOutpost, KwdPower)
EndFunction

Bool Function HasCargoLinkAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If FormCargoLinkMarker && Game.FindClosestReferenceOfTypeFromRef(FormCargoLinkMarker, akOutpost, 220.0) != None
		Return True
	EndIf
	If FormCargoLinkMarkerFueled && Game.FindClosestReferenceOfTypeFromRef(FormCargoLinkMarkerFueled, akOutpost, 220.0) != None
		Return True
	EndIf
	If FormCargoLinkOut && Game.FindClosestReferenceOfTypeFromRef(FormCargoLinkOut, akOutpost, 220.0) != None
		Return True
	EndIf
	If FormCargoLinkOutInter && Game.FindClosestReferenceOfTypeFromRef(FormCargoLinkOutInter, akOutpost, 220.0) != None
		Return True
	EndIf
	Return False
EndFunction

Bool Function HasSolidStorageAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	Return (FormStorageSolidSm && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidSm, akOutpost, 220.0) != None) \
		|| (FormStorageSolidMed && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidMed, akOutpost, 220.0) != None) \
		|| (FormStorageSolidLarge && Game.FindClosestReferenceOfTypeFromRef(FormStorageSolidLarge, akOutpost, 220.0) != None)
EndFunction

Bool Function HasBuilderAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	If FormBuilderAdaptiveFrame && Game.FindClosestReferenceOfTypeFromRef(FormBuilderAdaptiveFrame, akOutpost, 220.0) != None
		Return True
	EndIf
	Return HasNonBeaconRefWithKeyword(akOutpost, KwdBuilders)
EndFunction

Bool Function HasWarehouseAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return False
	EndIf
	Return (FormWarehouseSm && Game.FindClosestReferenceOfTypeFromRef(FormWarehouseSm, akOutpost, 220.0) != None) \
		|| (FormWarehouseMed && Game.FindClosestReferenceOfTypeFromRef(FormWarehouseMed, akOutpost, 220.0) != None) \
		|| (FormWarehouseLarge && Game.FindClosestReferenceOfTypeFromRef(FormWarehouseLarge, akOutpost, 220.0) != None)
EndFunction

Function SyncOutpostBuildFlags(ObjectReference akOutpost, Bool abIsKurtz)
	If !akOutpost || !akOutpost.Is3DLoaded()
		Return
	EndIf
	If abIsKurtz
		bKurtzHasExtractor = HasHarvesterAtOutpost(akOutpost)
		bKurtzHasPower = HasPowerAtOutpost(akOutpost)
		bKurtzHasStorage = HasSolidStorageAtOutpost(akOutpost)
		bKurtzHasCargoLink = HasCargoLinkAtOutpost(akOutpost)
	Else
		bZamkaHasExtractor = HasHarvesterAtOutpost(akOutpost)
		bZamkaHasPower = HasPowerAtOutpost(akOutpost)
		bZamkaHasStorage = HasSolidStorageAtOutpost(akOutpost)
		bZamkaHasCargoLink = HasCargoLinkAtOutpost(akOutpost)
		bZamkaHasBuilder = HasBuilderAtOutpost(akOutpost)
		bZamkaHasWarehouse = HasWarehouseAtOutpost(akOutpost)
	EndIf
EndFunction

Bool Function AreStageBuildingsComplete(Int aiStage)
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	SyncOutpostBuildFlags(outpostRef, aiStage <= 60)
	If aiStage == 50
		Return bKurtzHasExtractor && bKurtzHasPower && bKurtzHasStorage
	ElseIf aiStage == 60
		Return bKurtzHasCargoLink
	ElseIf aiStage == 90
		Return bZamkaHasExtractor && bZamkaHasPower && bZamkaHasStorage && bZamkaHasCargoLink
	ElseIf aiStage == 110
		Return bZamkaHasBuilder
	ElseIf aiStage == 112
		Return bZamkaHasWarehouse
	ElseIf aiStage == 114
		Return True
	EndIf
	Return True
EndFunction

Int Function CalcDeficit(Int aiReq, Int aiHave)
	If aiReq <= aiHave
		Return 0
	EndIf
	Return aiReq - aiHave
EndFunction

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
	If KwdHarvesters && HasUnpoweredInArray(akOutpost.FindAllReferencesWithKeyword(KwdHarvesters, 220.0), akOutpost)
		Return True
	EndIf
	If KwdBuilders && HasUnpoweredInArray(akOutpost.FindAllReferencesWithKeyword(KwdBuilders, 220.0), akOutpost)
		Return True
	EndIf
	If FormBuilderAdaptiveFrame && HasUnpoweredInArray(akOutpost.FindAllReferencesOfType(FormBuilderAdaptiveFrame, 220.0), akOutpost)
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
			sumGen = SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdOutpostPowerObj, 220.0), akOutpost, AVPowerGenerated)
		EndIf
		If AVPowerRequired
			If KwdHarvesters
				sumReq += SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdHarvesters, 220.0), akOutpost, AVPowerRequired)
			EndIf
			If KwdBuilders
				sumReq += SumActorValueInArray(akOutpost.FindAllReferencesWithKeyword(KwdBuilders, 220.0), akOutpost, AVPowerRequired)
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
	If !HasPowerAtOutpost(akOutpost) && GetStage() < 100
		Return False
	EndIf
	Float[] totals = GetOutpostPowerTotals(akOutpost)
	If totals[1] > 0.0
		Return totals[0] < totals[1]
	EndIf
	Return HasUnpoweredMachineAtOutpost(akOutpost)
EndFunction

Function CheckOutpostPowerHealth(ObjectReference akOutpost, Bool abShowPopup = True)
	If !akOutpost || !akOutpost.Is3DLoaded() || bAdvancingStage || bMenuBusy || bIntroBusy || GetStage() >= 120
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

Int Function SumKeywordContainerItem(ObjectReference akOutpost, Keyword akKwd, Form akItem)
	If !akOutpost || !akKwd || !akItem || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 220.0)
	If !refs
		Return 0
	EndIf
	Int total = 0
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted()
			total += r.GetItemCount(akItem)
		EndIf
		i += 1
	EndWhile
	Return total
EndFunction

ObjectReference Function EnsureZamkaOutpostRef()
	ResolveRuntimeForms()
	ObjectReference zRef = Alias_ZamkaOutpost.GetRef()
	If zRef && (zRef.Is3DLoaded() || !IsPlayerLandedOn(LocZamka, LocZamkaSurface))
		Return zRef
	EndIf
	If FormOutpostBeacon && IsPlayerLandedOn(LocZamka, LocZamkaSurface)
		Actor p = Game.GetPlayer()
		If p
			ObjectReference nearBeacon = Game.FindClosestReferenceOfTypeFromRef(FormOutpostBeacon, p, 220.0)
			If nearBeacon && !nearBeacon.IsDisabled() && !nearBeacon.IsDeleted()
				Alias_ZamkaOutpost.ForceRefTo(nearBeacon)
				Return nearBeacon
			EndIf
		EndIf
	EndIf
	Return zRef
EndFunction

ObjectReference Function FindFirstNonBeaconByForm(ObjectReference akOutpost, Form akBase)
	If !akOutpost || !akBase || !akOutpost.Is3DLoaded()
		Return None
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesOfType(akBase, 220.0)
	If !refs
		Return None
	EndIf
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			Return r
		EndIf
		i += 1
	EndWhile
	Return None
EndFunction

ObjectReference Function FindFirstNonBeaconByKeyword(ObjectReference akOutpost, Keyword akKwd)
	If !akOutpost || !akKwd || !akOutpost.Is3DLoaded()
		Return None
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 220.0)
	If !refs
		Return None
	EndIf
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			Return r
		EndIf
		i += 1
	EndWhile
	Return None
EndFunction

Int Function CountNonBeaconRefsByForm(ObjectReference akOutpost, Form akBase)
	If !akOutpost || !akBase || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesOfType(akBase, 220.0)
	If !refs
		Return 0
	EndIf
	Int cnt = 0
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			cnt += 1
		EndIf
		i += 1
	EndWhile
	Return cnt
EndFunction

Int Function CountNonBeaconRefsByKeyword(ObjectReference akOutpost, Keyword akKwd)
	If !akOutpost || !akKwd || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 220.0)
	If !refs
		Return 0
	EndIf
	Int cnt = 0
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			cnt += 1
		EndIf
		i += 1
	EndWhile
	Return cnt
EndFunction

Int Function CountIronHarvesters(ObjectReference akZamka)
	ResolveRuntimeForms()
	Return CountNonBeaconRefsByForm(akZamka, FormHarvesterIronSm) \
		+ CountNonBeaconRefsByForm(akZamka, FormHarvesterIronMed) \
		+ CountNonBeaconRefsByForm(akZamka, FormHarvesterIronLg)
EndFunction

Int Function CountDamagedInArray(ObjectReference[] akRefs, ObjectReference akOutpost)
	If !akRefs || akRefs.Length == 0
		Return 0
	EndIf
	Int cnt = 0
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			If r.IsDestroyed() || r.GetResourceDamage() > 0.0
				cnt += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return cnt
EndFunction

Int Function CountStoppedProducersInArray(ObjectReference[] akRefs, ObjectReference akOutpost)
	If !akRefs || akRefs.Length == 0
		Return 0
	EndIf
	Int cnt = 0
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			If !r.IsPowered() || !r.CanProduceForWorkshop() || (KwdProductionHalted != None && r.HasKeyword(KwdProductionHalted))
				cnt += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return cnt
EndFunction

Int Function CountUnpoweredBuildersInArray(ObjectReference[] akRefs, ObjectReference akOutpost)
	If !akRefs || akRefs.Length == 0
		Return 0
	EndIf
	Int cnt = 0
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			If !r.IsPowered() || (KwdProductionHalted != None && r.HasKeyword(KwdProductionHalted))
				cnt += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return cnt
EndFunction

Float Function SumOutpostContainerWeight(ObjectReference akOutpost, Form akContainerBase)
	If !akOutpost || !akContainerBase || !akOutpost.Is3DLoaded()
		Return 0.0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesOfType(akContainerBase, 220.0)
	If !refs
		Return 0.0
	EndIf
	Float total = 0.0
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted()
			total += r.GetWeightInContainer()
		EndIf
		i += 1
	EndWhile
	Return total
EndFunction

Float Function SumSolidStorageWeight(ObjectReference akZamka)
	ResolveRuntimeForms()
	Return SumOutpostContainerWeight(akZamka, FormStorageSolidSm) \
		+ SumOutpostContainerWeight(akZamka, FormStorageSolidMed) \
		+ SumOutpostContainerWeight(akZamka, FormStorageSolidLarge)
EndFunction

ObjectReference Function FindZamkaCargoMarker(ObjectReference akZamka)
	ResolveRuntimeForms()
	ObjectReference m = FindFirstNonBeaconByForm(akZamka, FormCargoLinkMarker)
	If !m && FormCargoLinkMarkerFueled
		m = FindFirstNonBeaconByForm(akZamka, FormCargoLinkMarkerFueled)
	EndIf
	If !m && KwdCargoLink
		m = FindFirstNonBeaconByKeyword(akZamka, KwdCargoLink)
	EndIf
	Return m
EndFunction

ObjectReference Function GetCargoInBox(ObjectReference akMarker, ObjectReference akOutpost)
	ResolveRuntimeForms()
	If akMarker && KwdLinkCargoIn
		ObjectReference b = akMarker.GetLinkedRef(KwdLinkCargoIn)
		If b
			Return b
		EndIf
	EndIf
	If akOutpost
		ObjectReference c = FindFirstNonBeaconByForm(akOutpost, FormCargoLinkIn)
		If !c
			c = FindFirstNonBeaconByForm(akOutpost, FormCargoLinkInInter)
		EndIf
		Return c
	EndIf
	Return None
EndFunction

ObjectReference Function GetCargoOutBox(ObjectReference akMarker, ObjectReference akOutpost)
	ResolveRuntimeForms()
	If akMarker && KwdLinkCargoOut
		ObjectReference b = akMarker.GetLinkedRef(KwdLinkCargoOut)
		If b
			Return b
		EndIf
	EndIf
	If akOutpost
		ObjectReference c = FindFirstNonBeaconByForm(akOutpost, FormCargoLinkOut)
		If !c
			c = FindFirstNonBeaconByForm(akOutpost, FormCargoLinkOutInter)
		EndIf
		Return c
	EndIf
	Return None
EndFunction

Int Function RepairAndClearHaltInArray(ObjectReference[] akRefs, ObjectReference akOutpost, Bool abClearHalt)
	If !akRefs || akRefs.Length == 0
		Return 0
	EndIf
	Int fixed = 0
	Int i = 0
	While i < akRefs.Length
		ObjectReference r = akRefs[i]
		If r != None && r != akOutpost && !r.IsDisabled() && !r.IsDeleted() && !IsOutpostBeaconRef(r)
			Bool didFix = False
			If r.IsDestroyed() || r.GetResourceDamage() > 0.0
				r.Repair()
				didFix = True
			EndIf
			If abClearHalt && KwdProductionHalted != None && r.HasKeyword(KwdProductionHalted)
				r.RemoveKeyword(KwdProductionHalted)
				didFix = True
			EndIf
			If didFix
				fixed += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return fixed
EndFunction

Int Function DiagnoseZamkaLine(ObjectReference akZamka)
	ResolveRuntimeForms()
	If !akZamka || !akZamka.Is3DLoaded()
		Return 0
	EndIf
	Float[] totals = GetOutpostPowerTotals(akZamka)
	fDiagPowGen = totals[0]
	fDiagPowReq = totals[1]

	ObjectReference[] harvs = None
	If KwdHarvesters
		harvs = akZamka.FindAllReferencesWithKeyword(KwdHarvesters, 220.0)
	EndIf
	ObjectReference[] blds = None
	If KwdBuilders
		blds = akZamka.FindAllReferencesWithKeyword(KwdBuilders, 220.0)
	EndIf
	ObjectReference[] pwr = None
	If KwdOutpostPowerObj
		pwr = akZamka.FindAllReferencesWithKeyword(KwdOutpostPowerObj, 220.0)
	EndIf
	ObjectReference[] clks = None
	If KwdCargoLink
		clks = akZamka.FindAllReferencesWithKeyword(KwdCargoLink, 220.0)
	EndIf

	iDiagDamaged = CountDamagedInArray(harvs, akZamka) \
		+ CountDamagedInArray(blds, akZamka) \
		+ CountDamagedInArray(pwr, akZamka) \
		+ CountDamagedInArray(clks, akZamka)
	iDiagHarvStopped = CountStoppedProducersInArray(harvs, akZamka)
	iDiagBldStopped = CountUnpoweredBuildersInArray(blds, akZamka)
	iDiagTotalHarv = CountNonBeaconRefsByKeyword(akZamka, KwdHarvesters)
	iDiagIronHarv = CountIronHarvesters(akZamka)

	iDiagHarvFe = SumKeywordContainerItem(akZamka, KwdHarvesters, ResIron)
	iDiagSolidFe = SumOutpostContainerItem(akZamka, FormStorageSolidSm, ResIron) \
		+ SumOutpostContainerItem(akZamka, FormStorageSolidMed, ResIron) \
		+ SumOutpostContainerItem(akZamka, FormStorageSolidLarge, ResIron)
	fDiagSolidWeight = SumSolidStorageWeight(akZamka)
	iDiagTransferFe = SumOutpostContainerItem(akZamka, FormTransferContainer, ResIron)

	iDiagBldAl = SumKeywordContainerItem(akZamka, KwdBuilders, ResAluminum)
	iDiagBldFe = SumKeywordContainerItem(akZamka, KwdBuilders, ResIron)
	iDiagFramesOut = SumOutpostContainerItem(akZamka, FormWarehouseSm, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(akZamka, FormWarehouseMed, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(akZamka, FormWarehouseLarge, ResAdaptiveFrame) \
		+ SumKeywordContainerItem(akZamka, KwdBuilders, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(akZamka, FormBuilderAdaptiveFrame, ResAdaptiveFrame)

	iDiagCargoInAl = 0
	iDiagCargoOutFe = 0
	iDiagKurtzOutAl = 0
	iDiagKurtzInAl = 0
	iDiagShipAl = 0
	iDiagCargoPaired = 0
	iDiagCargoFueledStalled = 0
	iDiagFramesEscaped = 0

	ObjectReference zMarker = FindZamkaCargoMarker(akZamka)
	ObjectReference inBox = GetCargoInBox(zMarker, akZamka)
	ObjectReference outBox = GetCargoOutBox(zMarker, akZamka)
	If inBox
		iDiagCargoInAl = inBox.GetItemCount(ResAluminum)
	Else
		iDiagCargoInAl = SumOutpostContainerItem(akZamka, FormCargoLinkIn, ResAluminum) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkInInter, ResAluminum) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkInLegacy, ResAluminum)
	EndIf
	If outBox
		iDiagCargoOutFe = outBox.GetItemCount(ResIron)
		iDiagFramesEscaped += outBox.GetItemCount(ResAdaptiveFrame)
	Else
		iDiagCargoOutFe = SumOutpostContainerItem(akZamka, FormCargoLinkOut, ResIron) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkOutInter, ResIron) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkOutLegacy, ResIron)
		iDiagFramesEscaped += SumOutpostContainerItem(akZamka, FormCargoLinkOut, ResAdaptiveFrame) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkOutInter, ResAdaptiveFrame) \
			+ SumOutpostContainerItem(akZamka, FormCargoLinkOutLegacy, ResAdaptiveFrame)
	EndIf

	If zMarker
		ObjectReference kMarker = None
		If KwdLinkCargoActive
			kMarker = zMarker.GetLinkedRef(KwdLinkCargoActive)
		EndIf
		If kMarker
			iDiagCargoPaired = 1
			If KwdLinkCargoOut
				ObjectReference kOutBox = kMarker.GetLinkedRef(KwdLinkCargoOut)
				If kOutBox
					iDiagKurtzOutAl = kOutBox.GetItemCount(ResAluminum)
				EndIf
			EndIf
			If KwdLinkCargoIn
				ObjectReference kInBox = kMarker.GetLinkedRef(KwdLinkCargoIn)
				If kInBox
					iDiagKurtzInAl = kInBox.GetItemCount(ResAluminum)
					iDiagFramesEscaped += kInBox.GetItemCount(ResAdaptiveFrame)
				EndIf
			EndIf
		EndIf
		If KwdLinkCargoShip
			ObjectReference cargoShip = zMarker.GetLinkedRef(KwdLinkCargoShip)
			If cargoShip
				iDiagShipAl = cargoShip.GetItemCount(ResAluminum)
				iDiagFramesEscaped += cargoShip.GetItemCount(ResAdaptiveFrame)
			EndIf
		EndIf
		If KwdCargoLinkFueled && zMarker.HasKeyword(KwdCargoLinkFueled)
			If !zMarker.CanProduceForWorkshop() || (KwdProductionHalted != None && zMarker.HasKeyword(KwdProductionHalted))
				iDiagCargoFueledStalled = 1
			EndIf
		EndIf
	EndIf

	If iDiagFramesOut >= 1
		Return 0
	EndIf
	If iDiagDamaged > 0
		Return 1
	EndIf
	If fDiagPowReq > 0.0 && fDiagPowGen < fDiagPowReq
		Return 2
	EndIf
	If iDiagHarvStopped > 0 || iDiagBldStopped > 0
		Return 3
	EndIf
	If iDiagIronHarv == 0
		Return 4
	EndIf
	If iDiagHarvFe > 0 && iDiagSolidFe == 0
		Return 5
	EndIf
	If iDiagSolidFe == 0 && (iDiagCargoOutFe > 0 || iDiagTransferFe > 0 || fDiagSolidWeight > 0.0)
		Return 6
	EndIf
	If iDiagCargoPaired == 0 || iDiagCargoFueledStalled > 0
		Return 7
	EndIf
	If iDiagCargoInAl == 0 && iDiagShipAl == 0 && iDiagKurtzOutAl == 0
		Return 8
	EndIf
	If iDiagFramesEscaped > 0
		Return 9
	EndIf
	If iDiagCargoInAl > 0 && iDiagSolidFe > 0
		Return 10
	EndIf
	Return 11
EndFunction

Function FlushIfNonEmpty(ObjectReference akRef, Int[] aiCounter)
	If akRef
		akRef.MoveContainerContentToUnfilledContainers()
		aiCounter[0] = aiCounter[0] + 1
	EndIf
EndFunction

Bool Function ConnectOutpostStep(ObjectReference akFrom, ObjectReference akTo, Int[] aiCounter)
	If !akFrom || !akTo || akFrom == akTo
		Return False
	EndIf
	akTo.RemoveTransferLink(akFrom)
	If akFrom.AddTransferLink(akTo)
		aiCounter[0] = aiCounter[0] + 1
		Return True
	EndIf
	Return False
EndFunction

Function VascoAssistRepairAndLinkZamka(Int[] aiStats)
	ResolveRuntimeForms()
	aiStats[0] = 0
	aiStats[1] = 0
	aiStats[2] = 0
	ObjectReference zamkaRef = EnsureZamkaOutpostRef()
	If !zamkaRef || !zamkaRef.Is3DLoaded()
		Return
	EndIf

	Int fixed = 0
	If KwdHarvesters
		fixed += RepairAndClearHaltInArray(zamkaRef.FindAllReferencesWithKeyword(KwdHarvesters, 220.0), zamkaRef, True)
	EndIf
	If KwdBuilders
		fixed += RepairAndClearHaltInArray(zamkaRef.FindAllReferencesWithKeyword(KwdBuilders, 220.0), zamkaRef, True)
	EndIf
	If KwdOutpostPowerObj
		fixed += RepairAndClearHaltInArray(zamkaRef.FindAllReferencesWithKeyword(KwdOutpostPowerObj, 220.0), zamkaRef, False)
	EndIf
	If KwdPower
		fixed += RepairAndClearHaltInArray(zamkaRef.FindAllReferencesWithKeyword(KwdPower, 220.0), zamkaRef, False)
	EndIf
	If KwdCargoLink
		fixed += RepairAndClearHaltInArray(zamkaRef.FindAllReferencesWithKeyword(KwdCargoLink, 220.0), zamkaRef, False)
	EndIf
	aiStats[0] = fixed

	ObjectReference ironHarv = FindFirstNonBeaconByForm(zamkaRef, FormHarvesterIronSm)
	If !ironHarv
		ironHarv = FindFirstNonBeaconByForm(zamkaRef, FormHarvesterIronMed)
	EndIf
	If !ironHarv
		ironHarv = FindFirstNonBeaconByForm(zamkaRef, FormHarvesterIronLg)
	EndIf
	If !ironHarv && KwdHarvesters
		ironHarv = FindFirstNonBeaconByKeyword(zamkaRef, KwdHarvesters)
	EndIf

	ObjectReference solidRef = FindFirstNonBeaconByForm(zamkaRef, FormStorageSolidSm)
	If !solidRef
		solidRef = FindFirstNonBeaconByForm(zamkaRef, FormStorageSolidMed)
	EndIf
	If !solidRef
		solidRef = FindFirstNonBeaconByForm(zamkaRef, FormStorageSolidLarge)
	EndIf

	ObjectReference zMarker = FindZamkaCargoMarker(zamkaRef)
	ObjectReference cargoInRef = GetCargoInBox(zMarker, zamkaRef)
	ObjectReference cargoOutRef = GetCargoOutBox(zMarker, zamkaRef)

	ObjectReference builderRef = FindFirstNonBeaconByForm(zamkaRef, FormBuilderAdaptiveFrame)
	If !builderRef && KwdBuilders
		builderRef = FindFirstNonBeaconByKeyword(zamkaRef, KwdBuilders)
	EndIf

	ObjectReference warehouseRef = FindFirstNonBeaconByForm(zamkaRef, FormWarehouseSm)
	If !warehouseRef
		warehouseRef = FindFirstNonBeaconByForm(zamkaRef, FormWarehouseMed)
	EndIf
	If !warehouseRef
		warehouseRef = FindFirstNonBeaconByForm(zamkaRef, FormWarehouseLarge)
	EndIf

	Int[] linkCnt = new Int[1]
	If solidRef && cargoOutRef
		solidRef.RemoveTransferLink(cargoOutRef)
	EndIf
	If ironHarv && cargoOutRef
		ironHarv.RemoveTransferLink(cargoOutRef)
	EndIf
	If cargoOutRef && builderRef
		cargoOutRef.RemoveTransferLink(builderRef)
		builderRef.RemoveTransferLink(cargoOutRef)
	EndIf
	If warehouseRef && cargoOutRef
		warehouseRef.RemoveTransferLink(cargoOutRef)
	EndIf

	ConnectOutpostStep(ironHarv, solidRef, linkCnt)
	ConnectOutpostStep(solidRef, builderRef, linkCnt)
	ConnectOutpostStep(cargoInRef, builderRef, linkCnt)
	ConnectOutpostStep(builderRef, warehouseRef, linkCnt)
	aiStats[1] = linkCnt[0]

	Int[] flushCnt = new Int[1]
	FlushIfNonEmpty(ironHarv, flushCnt)
	FlushIfNonEmpty(solidRef, flushCnt)
	FlushIfNonEmpty(cargoInRef, flushCnt)
	FlushIfNonEmpty(builderRef, flushCnt)
	aiStats[2] = flushCnt[0]

	iStage115StallTicks = 0
EndFunction

Function CheckZamkaProduction()
	If GetStage() != 115
		Return
	EndIf
	ObjectReference zamkaRef = EnsureZamkaOutpostRef()
	If !zamkaRef || !zamkaRef.Is3DLoaded()
		Return
	EndIf
	ResolveRuntimeForms()
	Int totalFrames = SumOutpostContainerItem(zamkaRef, FormWarehouseSm, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(zamkaRef, FormWarehouseMed, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(zamkaRef, FormWarehouseLarge, ResAdaptiveFrame) \
		+ SumKeywordContainerItem(zamkaRef, KwdBuilders, ResAdaptiveFrame) \
		+ SumOutpostContainerItem(zamkaRef, FormBuilderAdaptiveFrame, ResAdaptiveFrame)
	If totalFrames >= 1
		iStage115StallTicks = 0
		iLastReportedFault = 0
		bAutoDiagShownOnce = False
		AdvanceToStage(120)
		Return
	EndIf
	CheckOutpostPowerHealth(zamkaRef, !bInWorkshopMode)
	If !bAutoDiagShownOnce && !bInWorkshopMode && !bMenuBusy && !bIntroBusy && !Utility.IsGameMenuPaused() && IsPlayerAtAct2Outpost(115)
		Actor p = Game.GetPlayer()
		If p && p.GetSitState() == 0
			iStage115StallTicks += 1
			If iStage115StallTicks >= 10
				iStage115StallTicks = 0
				Int fault = DiagnoseZamkaLine(zamkaRef)
				If fault > 0 && fault != iLastReportedFault
					bAutoDiagShownOnce = True
					iLastReportedFault = fault
					If !(fault == 2 && bPowerAlertActive)
						Topic topFault = Game.GetFormFromFile(0x00000A78, "ElSecretoDeVasco.esm") as Topic
						SpeakLine(GetVascoActor(), topFault, True)
						ShowAct2ProductionDiagnostic(True)
					EndIf
				EndIf
			EndIf
		EndIf
	EndIf
EndFunction

Function GrantOrMigrateAct2CarryBonus(Bool abIsLegacyMigration)
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf
	Spell ab2 = Game.GetFormFromFile(0x0000081B, "ElSecretoDeVasco.esm") as Spell
	If !ab2
		Return
	EndIf
	If !p.HasSpell(ab2)
		If abIsLegacyMigration && AVCarryWeight
			p.ModValue(AVCarryWeight, -25.0)
		EndIf
		p.AddSpell(ab2, False)
	EndIf
	bLegacyCarryWeightMigrated = True
EndFunction

Function GrantAct2Reward()
	If bAct2RewardGranted
		Return
	EndIf
	bAct2RewardGranted = True

	Actor p = Game.GetPlayer()
	SyncVascoFollowAlias()
	If p
		GrantOrMigrateAct2CarryBonus(False)
		p.AddItem(ItemCredits, 9000, False)
	EndIf
	ObjectReference kRef = Alias_KurtzOutpost.GetRef()
	If kRef
		kRef.ModValue(AVHarvesterRateMult, 0.15)
	EndIf
	ObjectReference zRef = Alias_ZamkaOutpost.GetRef()
	If zRef
		zRef.ModValue(AVHarvesterRateMult, 0.15)
	EndIf
	Game.RewardPlayerXP(1000, True)
EndFunction

Function PlayPostWorkshopBriefing(Int aiStage)
	Actor vasco = GetVascoActor()
	If aiStage == 70
		SpeakLine(vasco, TopVascoA2ViajeZamka, True)
	ElseIf aiStage == 100
		SpeakLine(vasco, TopVascoA2ConectarRuta, True)
	ElseIf aiStage == 115
		SpeakLine(vasco, TopVascoA2ProduccionEspera, True)
	EndIf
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
	PendingPostWorkshopBriefStage = 0
	CancelTimer(TimerReturnOutpostPoll)
	CancelTimer(TimerShortageCheck)
	ClearAct2ResearchMission()
	ClearAct2SupplyMission()

	Message.ClearHelpMessages()
	If cur >= 20 && cur < 120
		SetObjectiveCompleted(cur, True)
	EndIf

	SetStage(aiNewStage)
	If aiNewStage < 120
		bAdvancingStage = False
	EndIf
	Actor vasco = GetVascoActor()

	If aiNewStage == 30
		SetObjectiveDisplayed(30, True, True)
		Self.SetActive(True)
		Utility.Wait(0.5)
		SpeakLine(vasco, TopVascoA2KurtzOrbita, True)
	ElseIf aiNewStage == 40
		SetObjectiveDisplayed(40, True, True)
		Self.SetActive(True)
		BringVascoCloseToPlayer(12.0)
		SpeakLine(vasco, TopVascoA2KurtzAterrizado, True)
	ElseIf aiNewStage == 50
		BringVascoCloseToPlayer(12.0)
		Utility.Wait(0.5)
		EvaluateAct2Materials(50, True, True)
	ElseIf aiNewStage == 60
		Utility.Wait(0.5)
		EvaluateAct2Materials(60, True, True)
	ElseIf aiNewStage == 70
		SetObjectiveDisplayed(70, True, True)
		Self.SetActive(True)
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 70
		Else
			Utility.Wait(0.5)
			PlayPostWorkshopBriefing(70)
		EndIf
	ElseIf aiNewStage == 80
		SetObjectiveDisplayed(80, True, True)
		Self.SetActive(True)
		BringVascoCloseToPlayer(12.0)
		SpeakLine(vasco, TopVascoA2ZamkaAterrizado, True)
	ElseIf aiNewStage == 90
		BringVascoCloseToPlayer(12.0)
		Utility.Wait(0.5)
		EvaluateAct2Materials(90, True, True)
	ElseIf aiNewStage == 100
		SetObjectiveDisplayed(100, True, True)
		Self.SetActive(True)
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 100
		Else
			Utility.Wait(0.5)
			PlayPostWorkshopBriefing(100)
		EndIf
	ElseIf aiNewStage == 110
		Utility.Wait(0.5)
		EvaluateAct2Materials(110, True, True)
	ElseIf aiNewStage == 112
		Utility.Wait(0.4)
		EvaluateAct2Materials(112, True, True)
	ElseIf aiNewStage == 114
		SetObjectiveDisplayed(114, True, True)
		Self.SetActive(True)
		Utility.Wait(0.4)
		PlayAct2StageBriefing(114)
	ElseIf aiNewStage == 115
		iStage115StallTicks = 0
		iLastReportedFault = 0
		bAutoDiagShownOnce = False
		SetObjectiveDisplayed(115, True, True)
		Self.SetActive(True)
		StartTimer(2.5, TimerProdPoll)
		If bInWorkshopMode
			PendingPostWorkshopBriefStage = 115
		Else
			Utility.Wait(0.5)
			PlayPostWorkshopBriefing(115)
		EndIf
	ElseIf aiNewStage >= 120
		CancelTimer(TimerProdPoll)
		BringVascoCloseToPlayer(5.0)
		Utility.Wait(0.5)
		Actor p = Game.GetPlayer()
		If p && TopPlayerA2Completado
			p.Say(TopPlayerA2Completado, None, True)
			Utility.Wait(7.3)
		EndIf
		If vasco && TopVascoA2CompletadoA
			SpeakLine(vasco, TopVascoA2CompletadoA, True)
			Utility.Wait(11.5)
		EndIf
		If vasco && TopVascoA2AdelantoA3
			SpeakLine(vasco, TopVascoA2AdelantoA3, True)
			Utility.Wait(13.15)
		EndIf
		GrantAct2Reward()
		MsgAct2Complete.Show()
		CompleteQuest()
	EndIf

	bAdvancingStage = False
EndFunction

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayer()
		If PendingPostWorkshopBriefStage > 0
			Int st = GetStage()
			If st == PendingPostWorkshopBriefStage
				PendingPostWorkshopBriefStage = 0
				bInWorkshopMode = False
				PlayPostWorkshopBriefing(st)
			Else
				PendingPostWorkshopBriefStage = 0
			EndIf
		EndIf
		CheckLocationProgression()
	EndIf
EndEvent

Event SpaceshipReference.OnLocationChange(SpaceshipReference akSender, Location akOldLoc, Location akNewLoc)
	If akSender == Game.GetPlayerHomeSpaceShip()
		If PendingPostWorkshopBriefStage > 0
			Int st = GetStage()
			If st == PendingPostWorkshopBriefStage
				PendingPostWorkshopBriefStage = 0
				bInWorkshopMode = False
				PlayPostWorkshopBriefing(st)
			Else
				PendingPostWorkshopBriefStage = 0
			EndIf
		EndIf
		CheckLocationProgression()
	EndIf
EndEvent

Event SpaceshipReference.OnShipScan(SpaceshipReference akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	Int st = GetStage()
	If st == 30 && aPlanet && LocKurtz && aPlanet.GetCurrentPlanet() == LocKurtz.GetCurrentPlanet()
		; Avisa que el escaneo de Kurtz esta listo
		SpeakLine(GetVascoActor(), TopVascoA2KurtzOrbita, True)
	EndIf
EndEvent

Event SpaceshipReference.OnShipLanding(SpaceshipReference akSender, bool abComplete)
	If abComplete
		CheckLocationProgression()
	EndIf
EndEvent

Event Actor.OnExitShipInterior(Actor akSender, ObjectReference akShip)
	Int st = GetStage()
	If akSender == Game.GetPlayer() && st >= 20 && st < 120 && !akSender.IsInSpace() && !akSender.IsInInterior()
		CheckLocationProgression()
		BringVascoCloseToPlayer(12.0)
	EndIf
EndEvent

Event Actor.OnOutpostPlaced(Actor akSource, ObjectReference akOutpostBeacon)
	Int st = GetStage()
	If !akOutpostBeacon || st < 20 || st >= 120
		Return
	EndIf
	If (st == 20 || st == 30 || st == 40) && (akOutpostBeacon.IsInLocation(LocKurtzSurface) || akOutpostBeacon.IsInLocation(LocKurtz) || IsPlayerLandedOn(LocKurtz, LocKurtzSurface))
		Alias_KurtzOutpost.ForceRefTo(akOutpostBeacon)
		If bAct2RewardGranted
			akOutpostBeacon.ModValue(AVHarvesterRateMult, 0.15)
		EndIf
		If st < 40
			If st == 20
				SetObjectiveCompleted(20, True)
				SetStage(30)
			EndIf
			SetObjectiveCompleted(30, True)
			SetStage(40)
			SetObjectiveCompleted(40, True)
		EndIf
		AdvanceToStage(50)
	ElseIf (st == 70 || st == 80) && (akOutpostBeacon.IsInLocation(LocZamkaSurface) || akOutpostBeacon.IsInLocation(LocZamka) || IsPlayerLandedOn(LocZamka, LocZamkaSurface))
		Alias_ZamkaOutpost.ForceRefTo(akOutpostBeacon)
		If bAct2RewardGranted
			akOutpostBeacon.ModValue(AVHarvesterRateMult, 0.15)
		EndIf
		If st == 70
			SetObjectiveCompleted(70, True)
			SetStage(80)
			SetObjectiveCompleted(80, True)
		EndIf
		AdvanceToStage(90)
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopMode(ReferenceAlias akSource, Bool aStart)
	bInWorkshopMode = aStart
	Int st = GetStage()
	If aStart
		CancelTimer(TimerShortageCheck)
		If st == 115
			CheckZamkaProduction()
		EndIf
		Return
	EndIf
	SyncOutpostBuildFlags(akSource.GetRef(), akSource == Alias_KurtzOutpost)
	If PendingPostWorkshopBriefStage > 0 && st == PendingPostWorkshopBriefStage
		Int briefSt = PendingPostWorkshopBriefStage
		PendingPostWorkshopBriefStage = 0
		Utility.Wait(0.4)
		PlayPostWorkshopBriefing(briefSt)
		CheckOutpostPowerHealth(akSource.GetRef(), True)
		Return
	EndIf
	CheckOutpostPowerHealth(akSource.GetRef(), True)
	If ((akSource == Alias_KurtzOutpost && (st == 50 || st == 60)) || (akSource == Alias_ZamkaOutpost && (st == 90 || st == 110 || st == 112))) && !bWaitingSupply
		If st == 112 && bHealed112MissingBuilder && !bZamkaHasBuilder
			EvaluateAct2Materials(110, False, True)
			Return
		EndIf
		ScheduleReactiveShortageCheck(0.8)
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopObjectPlaced(ReferenceAlias akSource, ObjectReference akReference)
	If !akReference
		Return
	EndIf
	CancelTimer(TimerShortageCheck)
	Int st = GetStage()
	ObjectReference outpostRef = akSource.GetRef()
	If akSource == Alias_KurtzOutpost
		If IsHarvesterRef(akReference)
			bKurtzHasExtractor = True
		EndIf
		If IsPowerRef(akReference)
			bKurtzHasPower = True
		EndIf
		If IsSolidStorageRef(akReference)
			bKurtzHasStorage = True
		EndIf
		If IsCargoLinkRef(akReference)
			bKurtzHasCargoLink = True
		EndIf
		SyncOutpostBuildFlags(outpostRef, True)
		If IsPowerRef(akReference) && bPowerAlertActive
			CheckOutpostPowerHealth(outpostRef, False)
		EndIf
		If st == 50 && bKurtzLinkedStorage && bKurtzHasExtractor && bKurtzHasPower && bKurtzHasStorage
			AdvanceToStage(60)
			Return
		EndIf
	ElseIf akSource == Alias_ZamkaOutpost
		If IsHarvesterRef(akReference)
			bZamkaHasExtractor = True
		EndIf
		If IsPowerRef(akReference)
			bZamkaHasPower = True
		EndIf
		If IsSolidStorageRef(akReference)
			bZamkaHasStorage = True
		EndIf
		If IsCargoLinkRef(akReference)
			bZamkaHasCargoLink = True
		EndIf
		If IsBuilderRef(akReference)
			bZamkaHasBuilder = True
		EndIf
		If IsWarehouseRef(akReference)
			bZamkaHasWarehouse = True
		EndIf
		SyncOutpostBuildFlags(outpostRef, False)
		If IsPowerRef(akReference) && bPowerAlertActive
			CheckOutpostPowerHealth(outpostRef, False)
		EndIf
		If st == 90 && bZamkaHasCargoLink && bZamkaHasExtractor && bZamkaHasStorage
			AdvanceToStage(100)
			Return
		EndIf
		If st == 110 && bZamkaHasBuilder && IsManufacturing1Researched()
			AdvanceToStage(112)
			Return
		EndIf
		If st == 112 && bHealed112MissingBuilder && bZamkaHasBuilder
			bHealed112MissingBuilder = False
			SetObjectiveCompleted(110, True)
			If bZamkaHasWarehouse
				AdvanceToStage(114)
			Else
				EvaluateAct2Materials(112, True, True)
			EndIf
			Return
		EndIf
		If st == 112 && bZamkaHasWarehouse && !bHealed112MissingBuilder
			AdvanceToStage(114)
			Return
		EndIf
	EndIf
	If (akSource == Alias_KurtzOutpost && (st == 50 || st == 60)) || (akSource == Alias_ZamkaOutpost && (st == 90 || st == 110 || st == 112))
		If bWaitingSupply
			If AreStageBuildingsComplete(st)
				ClearAct2SupplyMission()
				SetObjectiveDisplayed(st, True, True)
				Self.SetActive(True)
			ElseIf HasMaterialsForAct2Stage(st)
				CheckAct2SupplyResolved()
			Else
				RefreshSupplySubObjectives(st)
			EndIf
		ElseIf !bInWorkshopMode
			ScheduleReactiveShortageCheck(1.2)
		EndIf
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopObjectRemoved(ReferenceAlias akSource, ObjectReference akReference)
	Int st = GetStage()
	SyncOutpostBuildFlags(akSource.GetRef(), akSource == Alias_KurtzOutpost)
	If ((akSource == Alias_KurtzOutpost && (st == 50 || st == 60)) || (akSource == Alias_ZamkaOutpost && (st == 90 || st == 110 || st == 112))) && !bInWorkshopMode && !bWaitingSupply
		ScheduleReactiveShortageCheck(1.2)
	EndIf
EndEvent

Event ReferenceAlias.OnOutpostItemPowerOff(ReferenceAlias akSource, ObjectReference akPoweredItem)
	CheckOutpostPowerHealth(akSource.GetRef(), !bInWorkshopMode)
EndEvent

Event ReferenceAlias.OnOutpostItemPowerOn(ReferenceAlias akSource, ObjectReference akPoweredItem, ObjectReference akPowerGenerator)
	If bPowerAlertActive
		CheckOutpostPowerHealth(akSource.GetRef(), False)
	EndIf
EndEvent

Event ReferenceAlias.OnWorkshopOutputLink(ReferenceAlias akSourceAlias, ObjectReference akSource, ObjectReference akTarget)
	Int st = GetStage()
	If akSourceAlias == Alias_KurtzOutpost
		ObjectReference kRef = Alias_KurtzOutpost.GetRef()
		SyncOutpostBuildFlags(kRef, True)
		If st == 50
			If IsSolidStorageRef(akSource) && IsHarvesterRef(akTarget)
				Message mRev = Game.GetFormFromFile(0x00000A92, "ElSecretoDeVasco.esm") as Message
				If mRev
					mRev.Show()
				EndIf
				Topic topRev = Game.GetFormFromFile(0x00000A7B, "ElSecretoDeVasco.esm") as Topic
				SpeakLine(GetVascoActor(), topRev, True)
				Return
			EndIf
			If bKurtzHasStorage || IsSolidStorageRef(akTarget) || HasSolidStorageAtOutpost(kRef)
				bKurtzHasStorage = True
				bKurtzLinkedStorage = True
				If bKurtzHasPower
					AdvanceToStage(60)
				EndIf
				Return
			EndIf
		ElseIf st == 60
			If IsCargoLinkInRef(akTarget, kRef)
				Message mWrongK = Game.GetFormFromFile(0x00000A91, "ElSecretoDeVasco.esm") as Message
				If mWrongK
					mWrongK.Show()
				EndIf
				Topic topWrongK = Game.GetFormFromFile(0x00000A7A, "ElSecretoDeVasco.esm") as Topic
				SpeakLine(GetVascoActor(), topWrongK, True)
				Return
			EndIf
			If IsCargoLinkInRef(akSource, kRef) || IsCargoLinkOutRef(akSource, kRef)
				Message mRevK = Game.GetFormFromFile(0x00000A92, "ElSecretoDeVasco.esm") as Message
				If mRevK
					mRevK.Show()
				EndIf
				Topic topRevK = Game.GetFormFromFile(0x00000A7B, "ElSecretoDeVasco.esm") as Topic
				SpeakLine(GetVascoActor(), topRevK, True)
				Return
			EndIf
			If IsCargoLinkOutRef(akTarget, kRef) || (bKurtzHasCargoLink && (IsSolidStorageRef(akSource) || IsHarvesterRef(akSource)) && IsCargoLinkRef(akTarget))
				bKurtzHasCargoLink = True
				AdvanceToStage(70)
				Return
			EndIf
		EndIf
	ElseIf akSourceAlias == Alias_ZamkaOutpost && (st == 110 || st == 112 || st == 114)
		ObjectReference zRef = Alias_ZamkaOutpost.GetRef()
		If (IsBuilderRef(akSource) || IsWarehouseRef(akSource) || IsSolidStorageRef(akSource) || IsHarvesterRef(akSource)) && IsCargoLinkOutRef(akTarget, zRef)
			Message mToOut = Game.GetFormFromFile(0x00000A93, "ElSecretoDeVasco.esm") as Message
			If mToOut
				mToOut.Show()
			EndIf
			Topic topZOut = Game.GetFormFromFile(0x00000A7C, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topZOut, True)
			Return
		EndIf
		If IsCargoLinkOutRef(akSource, zRef) && IsBuilderRef(akTarget)
			Message mFromOut = Game.GetFormFromFile(0x00000A94, "ElSecretoDeVasco.esm") as Message
			If mFromOut
				mFromOut.Show()
			EndIf
			Topic topZFromOut = Game.GetFormFromFile(0x00000A7C, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topZFromOut, True)
			Return
		EndIf
		If (IsBuilderRef(akSource) && (IsSolidStorageRef(akTarget) || IsCargoLinkInRef(akTarget, zRef))) \
			|| (IsWarehouseRef(akSource) && IsBuilderRef(akTarget)) \
			|| (IsSolidStorageRef(akSource) && IsHarvesterRef(akTarget))
			Message mRevZ = Game.GetFormFromFile(0x00000A92, "ElSecretoDeVasco.esm") as Message
			If mRevZ
				mRevZ.Show()
			EndIf
			Topic topRevZ = Game.GetFormFromFile(0x00000A7B, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topRevZ, True)
			Return
		EndIf

		iZamkaLinksIn110 += 1
		If (IsSolidStorageRef(akSource) || IsHarvesterRef(akSource)) && IsBuilderRef(akTarget)
			bZamkaLinkSolidToBuilder = True
		EndIf
		If IsCargoLinkInRef(akSource, zRef) && IsBuilderRef(akTarget)
			bZamkaLinkCargoInToBuilder = True
		EndIf
		If IsBuilderRef(akSource) && IsWarehouseRef(akTarget)
			bZamkaLinkBuilderToWarehouse = True
			bZamkaLinkedToWarehouse = True
		EndIf
		SyncOutpostBuildFlags(zRef, False)
		If st == 114 && bZamkaHasBuilder && bZamkaHasWarehouse && bZamkaLinkSolidToBuilder && bZamkaLinkCargoInToBuilder && bZamkaLinkBuilderToWarehouse
			AdvanceToStage(115)
		EndIf
	EndIf
EndEvent

Event SQ_OutpostCargoLinkScript.SQ_OutpostCargoLinkChanged(SQ_OutpostCargoLinkScript akSender, Var[] akArgs)
	If GetStage() == 100 && akArgs && akArgs.Length >= 4
		ObjectReference newTarget = akArgs[3] as ObjectReference
		If newTarget
			AdvanceToStage(110)
		EndIf
	EndIf
EndEvent

Event Actor.OnPlayerCompleteResearch(Actor akSender, ObjectReference akBench, Location akLocation, ResearchProject akProject)
	If bWaitingResearch && IsManufacturing1Researched()
		CheckAct2ResearchResolved()
	EndIf
EndEvent

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer, int aiTransferReason)
	If bWaitingSupply
		CheckAct2SupplyResolved()
	ElseIf bWaitingResearchSupply
		CheckAct2ResearchResolved()
	EndIf
EndEvent

Event ObjectReference.OnItemRemoved(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer, int aiTransferReason)
	If !bInWorkshopMode && !bWaitingSupply && !bWaitingResearch && !bAdvancingStage && IsTrackedAct2Resource(akBaseItem)
		ScheduleReactiveShortageCheck(1.2)
	EndIf
EndEvent

Event OnTimer(Int aiTimerID)
	If aiTimerID == TimerProdPoll && GetStage() == 115
		CheckZamkaProduction()
		If GetStage() == 115
			StartTimer(2.5, TimerProdPoll)
		EndIf
	ElseIf aiTimerID == TimerSupplyPoll && bWaitingSupply
		CheckAct2SupplyResolved()
		If bWaitingSupply
			StartTimer(2.0, TimerSupplyPoll)
		EndIf
	ElseIf aiTimerID == TimerReturnOutpostPoll && PendingReturnBriefStage > 0
		CheckAct2OutpostReturnBriefing(False)
		If PendingReturnBriefStage > 0
			StartTimer(2.0, TimerReturnOutpostPoll)
		EndIf
	ElseIf aiTimerID == TimerResearchPoll && bWaitingResearch
		CheckLodgeResearchArrival()
		CheckAct2ResearchResolved()
		If bWaitingResearch
			StartTimer(2.0, TimerResearchPoll)
		EndIf
	ElseIf aiTimerID == TimerShortageCheck
		CheckReactiveAct2Shortage()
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
			If vEsc.IsInCombat() || inSpaceEsc || pEsc.IsInInterior() || bInWorkshopMode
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

Int Function SumOutpostContainerItem(ObjectReference akOutpost, Form akContainerBase, Form akItem)
	If !akOutpost || !akContainerBase || !akItem || !akOutpost.Is3DLoaded()
		Return 0
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesOfType(akContainerBase, 220.0)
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

ObjectReference Function GetActiveOutpostForStage(Int aiStage)
	If aiStage <= 60
		Return Alias_KurtzOutpost.GetRef()
	EndIf
	Return Alias_ZamkaOutpost.GetRef()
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

Int[] Function GetStageRemainingRequirements(Int aiStage)
	; Indices: [0]=Fe, [1]=Al, [2]=W, [3]=Cu, [4]=Be, [5]=Fr, [6]=ZW, [7]=Se, [8]=Ti
	Int[] req = new Int[9]
	SyncOutpostBuildFlags(GetActiveOutpostForStage(aiStage), aiStage <= 60)
	If aiStage == 50
		If !bKurtzHasExtractor
			req[0] = req[0] + 5
			req[1] = req[1] + 4
			req[2] = req[2] + 2
		EndIf
		If !bKurtzHasPower
			req[1] = req[1] + 4
			req[3] = req[3] + 3
			req[4] = req[4] + 2
		EndIf
		If !bKurtzHasStorage
			req[0] = req[0] + 6
			req[1] = req[1] + 5
			req[5] = req[5] + 3
		EndIf
	ElseIf aiStage == 60
		If !bKurtzHasCargoLink
			req[0] = 20
			req[1] = 12
			req[4] = 2
			req[6] = 2
		EndIf
	ElseIf aiStage == 90
		If !bZamkaHasExtractor
			req[0] = req[0] + 5
			req[1] = req[1] + 4
			req[2] = req[2] + 2
		EndIf
		If !bZamkaHasPower
			req[1] = req[1] + 4
			req[3] = req[3] + 3
			req[4] = req[4] + 2
		EndIf
		If !bZamkaHasStorage
			req[0] = req[0] + 6
			req[1] = req[1] + 5
			req[5] = req[5] + 3
		EndIf
		If !bZamkaHasCargoLink
			req[0] = req[0] + 20
			req[1] = req[1] + 12
			req[4] = req[4] + 2
			req[6] = req[6] + 2
		EndIf
	ElseIf aiStage == 110
		If !bZamkaHasBuilder
			req[1] = req[1] + 8
			req[6] = req[6] + 3
			req[2] = req[2] + 4
			req[7] = req[7] + 2
		EndIf
	ElseIf aiStage == 112
		If !bZamkaHasWarehouse
			req[1] = req[1] + 6
			req[5] = req[5] + 3
			req[8] = req[8] + 5
		EndIf
	EndIf
	Return req
EndFunction

Bool Function HasMaterialsForAct2Stage(Int aiStage)
	ResolveRuntimeForms()
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	If AreStageBuildingsComplete(aiStage)
		Return True
	EndIf
	Int[] req = GetStageRemainingRequirements(aiStage)
	If req[0] > 0 && GetTotalCount(ResIron, outpostRef) < req[0]
		Return False
	EndIf
	If req[1] > 0 && GetTotalCount(ResAluminum, outpostRef) < req[1]
		Return False
	EndIf
	If req[2] > 0 && GetTotalCount(ResTungsten, outpostRef) < req[2]
		Return False
	EndIf
	If req[3] > 0 && GetTotalCount(ResCopperRuntime, outpostRef) < req[3]
		Return False
	EndIf
	If req[4] > 0 && GetTotalCount(ResBeryllium, outpostRef) < req[4]
		Return False
	EndIf
	If req[5] > 0 && GetTotalCount(ResAdaptiveFrame, outpostRef) < req[5]
		Return False
	EndIf
	If req[6] > 0 && GetTotalCount(ResZeroWire, outpostRef) < req[6]
		Return False
	EndIf
	If req[7] > 0 && GetTotalCount(ResSealant, outpostRef) < req[7]
		Return False
	EndIf
	If req[8] > 0 && GetTotalCount(ResTitanium, outpostRef) < req[8]
		Return False
	EndIf
	Return True
EndFunction

Bool Function HasIndustrialBenchAtOutpost(ObjectReference akOutpost)
	ResolveRuntimeForms()
	If !akOutpost || !akOutpost.Is3DLoaded() || !FormWorkbenchIndustrial
		Return False
	EndIf
	Return akOutpost.FindAllReferencesOfType(FormWorkbenchIndustrial, 250.0).Length > 0
EndFunction

Bool Function CanCraftMissingLocally(Int aiStage)
	ResolveRuntimeForms()
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	Int[] req = GetStageRemainingRequirements(aiStage)
	Int defFr = CalcDeficit(req[5], GetTotalCount(ResAdaptiveFrame, outpostRef))
	Int defZw = CalcDeficit(req[6], GetTotalCount(ResZeroWire, outpostRef))
	If defFr == 0 && defZw == 0
		Return False
	EndIf
	Int w = GetTotalCount(ResTungsten, outpostRef)
	Int be = GetTotalCount(ResBeryllium, outpostRef)
	Int se = GetTotalCount(ResSealant, outpostRef)
	Int ti = GetTotalCount(ResTitanium, outpostRef)
	If CalcDeficit(req[2], w) > 0 || CalcDeficit(req[4], be) > 0 || CalcDeficit(req[7], se) > 0 || CalcDeficit(req[8], ti) > 0
		Return False
	EndIf
	Int wbAl = 4
	Int wbFe = 3
	If HasIndustrialBenchAtOutpost(outpostRef)
		wbAl = 0
		wbFe = 0
	EndIf
	Int fe = GetTotalCount(ResIron, outpostRef)
	Int al = GetTotalCount(ResAluminum, outpostRef)
	Int cu = GetTotalCount(ResCopperRuntime, outpostRef)
	Int ag = GetTotalCount(ResSilverRuntime, outpostRef)
	Return fe >= (req[0] + defFr + wbFe) && al >= (req[1] + defFr + wbAl) && cu >= (req[3] + defZw) && ag >= defZw
EndFunction

Function ClearAct2SupplyMission()
	bWaitingSupply = False
	bWaitingResearchSupply = False
	PausedSupplyStage = 0
	CancelTimer(TimerSupplyPoll)
	CancelTimer(TimerShortageCheck)
	ResolveRuntimeForms()
	If SupplyQuest
		SupplyQuest.SetObjectiveDisplayed(11, False)
		SupplyQuest.SetObjectiveDisplayed(12, False)
		SupplyQuest.SetObjectiveDisplayed(13, False)
		SupplyQuest.SetObjectiveDisplayed(14, False)
		SupplyQuest.SetObjectiveDisplayed(15, False)
		SupplyQuest.SetObjectiveDisplayed(16, False)
		SupplyQuest.SetObjectiveDisplayed(20, False)
		SupplyQuest.SetObjectiveDisplayed(21, False)
		SupplyQuest.SetObjectiveDisplayed(30, False)
		SupplyQuest.SetObjectiveDisplayed(35, False)
		SupplyQuest.SetObjectiveDisplayed(40, False)
		SupplyQuest.SetObjectiveDisplayed(41, False)
		SupplyQuest.SetActive(False)
	EndIf
EndFunction

Bool Function ShowMissingBreakdownMessage(Int aiStage)
	ResolveRuntimeForms()
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	Int[] req = GetStageRemainingRequirements(aiStage)
	Int fe = GetTotalCount(ResIron, outpostRef)
	Int al = GetTotalCount(ResAluminum, outpostRef)
	Int w = GetTotalCount(ResTungsten, outpostRef)
	Int cu = GetTotalCount(ResCopperRuntime, outpostRef)
	Int be = GetTotalCount(ResBeryllium, outpostRef)
	Int fr = GetTotalCount(ResAdaptiveFrame, outpostRef)
	Int zw = GetTotalCount(ResZeroWire, outpostRef)
	Int se = GetTotalCount(ResSealant, outpostRef)
	Int ti = GetTotalCount(ResTitanium, outpostRef)

	If CanCraftMissingLocally(aiStage)
		Int defFr = CalcDeficit(req[5], fr)
		Int defZw = CalcDeficit(req[6], zw)
		Message mLocal = Game.GetFormFromFile(0x00000A84, "ElSecretoDeVasco.esm") as Message
		If mLocal
			Int lbtn = mLocal.Show(defFr as Float, defZw as Float)
			If lbtn == 1
				Return OpenMaterialLookupSubmenu()
			ElseIf lbtn == 0 || lbtn == 2
				bCloseTransceiverNow = True
			EndIf
			Return False
		EndIf
	EndIf

	Int btn = 1
	If aiStage == 50
		Message m50 = Game.GetFormFromFile(0x00000A4A, "ElSecretoDeVasco.esm") as Message
		If m50
			btn = m50.Show( \
				CalcDeficit(req[0], fe) as Float, \
				CalcDeficit(req[1], al) as Float, \
				CalcDeficit(req[2], w) as Float, \
				CalcDeficit(req[3], cu) as Float, \
				CalcDeficit(req[4], be) as Float, \
				CalcDeficit(req[5], fr) as Float \
			)
		EndIf
	ElseIf aiStage == 60
		Message m60 = Game.GetFormFromFile(0x00000A4B, "ElSecretoDeVasco.esm") as Message
		If m60
			btn = m60.Show(fe as Float, al as Float, be as Float, zw as Float)
		EndIf
	ElseIf aiStage == 90
		Message m90 = Game.GetFormFromFile(0x00000A4C, "ElSecretoDeVasco.esm") as Message
		If m90
			btn = m90.Show( \
				CalcDeficit(req[0], fe) as Float, \
				CalcDeficit(req[1], al) as Float, \
				CalcDeficit(req[4], be) as Float, \
				CalcDeficit(req[2], w) as Float, \
				CalcDeficit(req[3], cu) as Float, \
				CalcDeficit(req[6], zw) as Float, \
				CalcDeficit(req[5], fr) as Float \
			)
		EndIf
	ElseIf aiStage == 110
		Message m110 = Game.GetFormFromFile(0x00000A4D, "ElSecretoDeVasco.esm") as Message
		If m110
			btn = m110.Show( \
				CalcDeficit(req[1], al) as Float, \
				CalcDeficit(req[6], zw) as Float, \
				CalcDeficit(req[2], w) as Float, \
				CalcDeficit(req[7], se) as Float \
			)
		EndIf
	ElseIf aiStage == 112
		Message m112 = Game.GetFormFromFile(0x00000A80, "ElSecretoDeVasco.esm") as Message
		If m112
			btn = m112.Show( \
				CalcDeficit(req[5], fr) as Float, \
				CalcDeficit(req[1], al) as Float, \
				CalcDeficit(req[8], ti) as Float \
			)
		EndIf
	EndIf

	If btn == 0
		Return OpenMaterialLookupSubmenu()
	ElseIf btn == 1 || btn == 2
		bCloseTransceiverNow = True
	EndIf
	Return False
EndFunction

Function RefreshSupplySubObjectives(Int aiStage)
	ResolveRuntimeForms()
	If !SupplyQuest
		Return
	EndIf
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	Int[] req = GetStageRemainingRequirements(aiStage)

	Int taskObj = 12
	If aiStage == 50
		taskObj = 11
	ElseIf aiStage == 60
		taskObj = 12
	ElseIf aiStage == 90
		taskObj = 13
	ElseIf aiStage == 110
		taskObj = 14
	ElseIf aiStage == 112
		taskObj = 16
	EndIf

	Bool craftLocal = CanCraftMissingLocally(aiStage)
	Bool needCraft = CalcDeficit(req[5], GetTotalCount(ResAdaptiveFrame, outpostRef)) > 0 || CalcDeficit(req[6], GetTotalCount(ResZeroWire, outpostRef)) > 0
	Bool needAl = CalcDeficit(req[1], GetTotalCount(ResAluminum, outpostRef)) > 0
	Bool needFeOrCu = CalcDeficit(req[0], GetTotalCount(ResIron, outpostRef)) > 0 || CalcDeficit(req[3], GetTotalCount(ResCopperRuntime, outpostRef)) > 0

	If SupplyQuest.GetStage() < 10
		SupplyQuest.SetStage(10)
	EndIf
	SupplyQuest.SetObjectiveDisplayed(11, False)
	SupplyQuest.SetObjectiveDisplayed(12, False)
	SupplyQuest.SetObjectiveDisplayed(13, False)
	SupplyQuest.SetObjectiveDisplayed(14, False)
	SupplyQuest.SetObjectiveDisplayed(16, False)
	SupplyQuest.SetObjectiveDisplayed(taskObj, True, True)
	If craftLocal
		SupplyQuest.SetObjectiveDisplayed(20, False)
		SupplyQuest.SetObjectiveDisplayed(21, False)
		SupplyQuest.SetObjectiveDisplayed(30, False)
		SupplyQuest.SetObjectiveDisplayed(40, False)
		SupplyQuest.SetObjectiveDisplayed(41, False)
		SupplyQuest.SetObjectiveDisplayed(35, True, True)
	Else
		SupplyQuest.SetObjectiveDisplayed(35, False)
		SupplyQuest.SetObjectiveDisplayed(20, True, True)
		SupplyQuest.SetObjectiveDisplayed(21, True, True)
		SupplyQuest.SetObjectiveDisplayed(30, needCraft, needCraft)
		SupplyQuest.SetObjectiveDisplayed(40, needAl, needAl)
		SupplyQuest.SetObjectiveDisplayed(41, needFeOrCu, needFeOrCu)
	EndIf
	SupplyQuest.SetActive(True)
EndFunction

Bool Function ActivateAct2SupplyMission(Int aiStage, Bool abShowPopup = True, Bool abSpeak = True)
	ResolveRuntimeForms()
	bWaitingSupply = True
	PausedSupplyStage = aiStage

	If IsObjectiveDisplayed(aiStage)
		SetObjectiveDisplayed(aiStage, False)
	EndIf
	Self.SetActive(False)

	RefreshSupplySubObjectives(aiStage)

	StartTimer(2.0, TimerSupplyPoll)

	Bool craftLocal = CanCraftMissingLocally(aiStage)
	Bool wantGuideVoice = False
	If abShowPopup
		wantGuideVoice = ShowMissingBreakdownMessage(aiStage)
	EndIf
	If wantGuideVoice
		Return True
	EndIf
	If abSpeak
		Topic topPause = None
		If craftLocal
			topPause = Game.GetFormFromFile(0x00000A77, "ElSecretoDeVasco.esm") as Topic
		EndIf
		If !topPause
			topPause = Game.GetFormFromFile(0x00000A67, "ElSecretoDeVasco.esm") as Topic
		EndIf
		SpeakLine(GetVascoActor(), topPause, True)
	EndIf
	Return False
EndFunction

Function PlayAct2StageBriefing(Int aiStage)
	Actor vasco = GetVascoActor()
	If aiStage == 50
		SpeakLine(vasco, TopVascoA2KurtzExtraccion, True)
	ElseIf aiStage == 60
		If TopVascoA2CargoLinkIntro
			SpeakLine(vasco, TopVascoA2CargoLinkIntro, True)
			If !WaitForVascoLineInStage(vasco, 60, 23.0)
				Return
			EndIf
		EndIf
		SpeakLine(vasco, TopVascoA2CargoLinkCajas, True)
	ElseIf aiStage == 90
		SpeakLine(vasco, TopVascoA2ZamkaBase, True)
	ElseIf aiStage == 110
		bBriefedStep110Split = True
		SpeakLine(vasco, TopVascoA2FabricadorIntro, True)
	ElseIf aiStage == 112
		SpeakLine(vasco, TopVascoA2FabricadorEnlaces, True)
	ElseIf aiStage == 114
		Topic topConectar = Game.GetFormFromFile(0x00000A74, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(vasco, topConectar, True)
	EndIf
EndFunction

ElSecretoDeVasco_AcademyController Function GetAcademyController()
	ResolveRuntimeForms()
	Return AcademyQuest as ElSecretoDeVasco_AcademyController
EndFunction

ElSecretoDeVasco_Act3Controller Function GetAct3Controller()
	Return Game.GetFormFromFile(0x00000825, "ElSecretoDeVasco.esm") as ElSecretoDeVasco_Act3Controller
EndFunction

Function OnAcademyGraduated()
	bWaitingSkill = False
	CancelTimer(TimerShortageCheck)
	If GetStage() != 110
		ClearAct2ResearchMission()
		Return
	EndIf
	If !IsManufacturing1Researched()
		ActivateAct2ResearchMission(True, !HasMaterialsForResearch1())
	Else
		ClearAct2ResearchMission()
		EvaluateAct2Materials(110, True, True)
	EndIf
EndFunction

Bool Function IsManufacturing1Researched()
	ResolveRuntimeForms()
	If !ProjManufacturing1
		Return True
	EndIf
	Return Game.IsResearchComplete(ProjManufacturing1)
EndFunction

Bool Function HasOutpostEngineeringSkill()
	ResolveRuntimeForms()
	If !PerkOutpostEngineering
		Return True
	EndIf
	Actor p = Game.GetPlayer()
	Return p && p.HasPerk(PerkOutpostEngineering)
EndFunction

Bool Function ShowSkillRequirementMessage()
	ResolveRuntimeForms()
	Message mSkill = Game.GetFormFromFile(0x00000A4F, "ElSecretoDeVasco.esm") as Message
	If !mSkill
		Return False
	EndIf
	Int btn = mSkill.Show()
	If btn == 1 || btn == 2
		bCloseTransceiverNow = True
	EndIf
	Return btn == 0
EndFunction

Function PlayVascoSkillLesson()
	Actor vasco = GetVascoActor()
	Topic topSkillPause = Game.GetFormFromFile(0x00000A6D, "ElSecretoDeVasco.esm") as Topic
	Topic topSkillDetail = Game.GetFormFromFile(0x00000A6E, "ElSecretoDeVasco.esm") as Topic
	If topSkillPause
		SpeakLine(vasco, topSkillPause, True)
		WaitForVascoLineInStage(vasco, 110, 29.0)
	EndIf
	If topSkillDetail && (bWaitingSkill || !HasOutpostEngineeringSkill())
		SpeakLine(vasco, topSkillDetail, True)
	EndIf
EndFunction

Function ClearAct2ResearchMission()
	bWaitingResearch = False
	bWaitingSkill = False
	bWaitingResearchSupply = False
	CancelTimer(TimerResearchPoll)
	ResolveRuntimeForms()
	If ResearchQuest
		ResearchQuest.SetObjectiveDisplayed(5, False)
		ResearchQuest.SetObjectiveDisplayed(10, False)
		ResearchQuest.SetObjectiveDisplayed(20, False)
		ResearchQuest.SetObjectiveDisplayed(21, False)
		ResearchQuest.SetObjectiveDisplayed(22, False)
		ResearchQuest.SetActive(False)
	EndIf
	If SupplyQuest
		SupplyQuest.SetObjectiveDisplayed(15, False)
		If !bWaitingSupply
			SupplyQuest.SetActive(False)
		EndIf
	EndIf
EndFunction

Bool Function HasMaterialsForResearch1()
	ResolveRuntimeForms()
	Return GetTotalCount(ResZeroWire) >= 2 \
		&& GetTotalCount(ResAdaptiveFrame) >= 3 \
		&& GetTotalCount(ResIron) >= 3 \
		&& GetTotalCount(ResSealant) >= 3
EndFunction

Bool Function ShowResearchSupplyMessage()
	ResolveRuntimeForms()
	Message mResMats = Game.GetFormFromFile(0x00000A50, "ElSecretoDeVasco.esm") as Message
	If !mResMats
		Return False
	EndIf
	Int btn = mResMats.Show( \
		GetTotalCount(ResZeroWire) as Float, \
		GetTotalCount(ResAdaptiveFrame) as Float, \
		GetTotalCount(ResIron) as Float, \
		GetTotalCount(ResSealant) as Float \
	)
	If btn == 0
		Return OpenMaterialLookupSubmenu()
	ElseIf btn == 1 || btn == 2
		bCloseTransceiverNow = True
	EndIf
	Return False
EndFunction

Bool Function ActivateResearchSupplySubbranch(Bool abShowPopup = True, Bool abSpeak = True)
	ResolveRuntimeForms()
	bWaitingResearch = True
	bWaitingSkill = False
	bWaitingResearchSupply = True
	bWaitingSupply = False
	PausedSupplyStage = 0

	If IsObjectiveDisplayed(110)
		SetObjectiveDisplayed(110, False)
	EndIf
	Self.SetActive(False)

	If ResearchQuest
		ResearchQuest.SetObjectiveDisplayed(5, False)
		ResearchQuest.SetObjectiveDisplayed(10, False)
		ResearchQuest.SetObjectiveDisplayed(20, False)
		ResearchQuest.SetObjectiveDisplayed(21, False)
		ResearchQuest.SetObjectiveDisplayed(22, False)
		ResearchQuest.SetActive(False)
	EndIf

	If SupplyQuest
		If SupplyQuest.GetStage() < 10
			SupplyQuest.SetStage(10)
		EndIf
		SupplyQuest.SetObjectiveDisplayed(11, False)
		SupplyQuest.SetObjectiveDisplayed(12, False)
		SupplyQuest.SetObjectiveDisplayed(13, False)
		SupplyQuest.SetObjectiveDisplayed(14, False)
		SupplyQuest.SetObjectiveDisplayed(20, False)
		SupplyQuest.SetObjectiveDisplayed(21, False)
		SupplyQuest.SetObjectiveDisplayed(30, False)
		SupplyQuest.SetObjectiveDisplayed(35, False)
		SupplyQuest.SetObjectiveDisplayed(40, False)
		SupplyQuest.SetObjectiveDisplayed(41, False)
		SupplyQuest.SetObjectiveDisplayed(15, True, True)
		SupplyQuest.SetActive(True)
	EndIf

	StartTimer(2.0, TimerResearchPoll)

	Bool wantGuideVoice = False
	If abShowPopup
		wantGuideVoice = ShowResearchSupplyMessage()
	EndIf
	If wantGuideVoice
		Return True
	EndIf
	If abSpeak
		Topic topPauseResMats = Game.GetFormFromFile(0x00000A70, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), topPauseResMats, True)
	EndIf
	Return False
EndFunction

Bool Function ShowResearchRequirementMessage()
	ResolveRuntimeForms()
	Message mRes = Game.GetFormFromFile(0x00000A4E, "ElSecretoDeVasco.esm") as Message
	If !mRes
		Return False
	EndIf
	Int btn = mRes.Show( \
		GetTotalCount(ResZeroWire) as Float, \
		GetTotalCount(ResAdaptiveFrame) as Float, \
		GetTotalCount(ResIron) as Float, \
		GetTotalCount(ResSealant) as Float \
	)
	If btn == 0
		Return OpenMaterialLookupSubmenu()
	ElseIf btn == 1 || btn == 2
		bCloseTransceiverNow = True
	EndIf
	Return False
EndFunction

Bool Function ActivateAct2ResearchMission(Bool abShowPopup = True, Bool abSpeak = True)
	ClearAct2SupplyMission()
	ResolveRuntimeForms()
	bWaitingResearch = True

	If IsObjectiveDisplayed(110)
		SetObjectiveDisplayed(110, False)
	EndIf
	Self.SetActive(False)

	If !HasOutpostEngineeringSkill()
		bWaitingSkill = True
		bWaitingResearchSupply = False
		If ResearchQuest
			ResearchQuest.SetObjectiveDisplayed(5, False)
			ResearchQuest.SetObjectiveDisplayed(10, False)
			ResearchQuest.SetObjectiveDisplayed(20, False)
			ResearchQuest.SetObjectiveDisplayed(21, False)
			ResearchQuest.SetObjectiveDisplayed(22, False)
			ResearchQuest.SetActive(False)
		EndIf
		ElSecretoDeVasco_AcademyController acad = GetAcademyController()
		If acad
			acad.StartAcademySubbranch()
			StartTimer(2.0, TimerResearchPoll)
			Return False
		EndIf
		If ResearchQuest
			If ResearchQuest.GetStage() < 10
				ResearchQuest.SetStage(10)
			EndIf
			ResearchQuest.SetObjectiveDisplayed(5, True, True)
			ResearchQuest.SetActive(True)
		EndIf

		StartTimer(2.0, TimerResearchPoll)

		Bool wantFullLesson = False
		If abShowPopup
			wantFullLesson = ShowSkillRequirementMessage()
		EndIf
		If wantFullLesson || abSpeak
			PlayVascoSkillLesson()
		EndIf
		Return False
	EndIf

	bWaitingSkill = False
	If !HasMaterialsForResearch1()
		Return ActivateResearchSupplySubbranch(abShowPopup, abSpeak)
	EndIf

	bWaitingResearchSupply = False
	If SupplyQuest
		SupplyQuest.SetObjectiveDisplayed(15, False)
		SupplyQuest.SetActive(False)
	EndIf

	If ResearchQuest
		If ResearchQuest.GetStage() < 10
			ResearchQuest.SetStage(10)
		EndIf
		ResearchQuest.SetObjectiveDisplayed(5, False)
		ResearchQuest.SetObjectiveDisplayed(20, False)
		ResearchQuest.SetObjectiveDisplayed(21, False)
		ResearchQuest.SetObjectiveDisplayed(22, False)
		ResearchQuest.SetObjectiveDisplayed(10, True, True)
		ResearchQuest.SetActive(True)
	EndIf

	StartTimer(2.0, TimerResearchPoll)

	Bool wantGuideVoice = False
	If abShowPopup
		wantGuideVoice = ShowResearchRequirementMessage()
	EndIf
	If wantGuideVoice
		Return True
	EndIf
	If abSpeak
		Topic topPause = Game.GetFormFromFile(0x00000A6A, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), topPause, True)
	EndIf
	Return False
EndFunction

Function CheckLodgeResearchArrival()
	If !bWaitingResearch || bWaitingSkill || bWaitingResearchSupply || bExplainedLodgeResearch
		Return
	EndIf
	ResolveRuntimeForms()
	Actor p = Game.GetPlayer()
	If !p || !LodgeResearchRef || !p.IsInInterior()
		Return
	EndIf
	Cell pCell = p.GetParentCell()
	Cell lCell = LodgeResearchRef.GetParentCell()
	If !pCell || !lCell || pCell != lCell
		Return
	EndIf
	If p.GetDistance(LodgeResearchRef) < 16.0
		bExplainedLodgeResearch = True
		Actor vasco = GetVascoActor()
		If vasco && (vasco.GetParentCell() != lCell || vasco.GetDistance(LodgeResearchRef) > 8.0)
			vasco.MoveTo(LodgeResearchRef)
			vasco.EvaluatePackage()
		EndIf
		Topic topTip = Game.GetFormFromFile(0x00000A6B, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(vasco, topTip, True)
	EndIf
EndFunction

Function CheckAct2ResearchResolved()
	If !bWaitingResearch || bEvaluatingSupply
		Return
	EndIf
	bEvaluatingSupply = True
	If GetStage() != 110
		ClearAct2ResearchMission()
		bEvaluatingSupply = False
		Return
	EndIf
	If IsManufacturing1Researched()
		ClearAct2ResearchMission()
		Topic topDone = Game.GetFormFromFile(0x00000A6C, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), topDone, True)
		Utility.Wait(12.2)
		bEvaluatingSupply = False
		EvaluateAct2Materials(110, True, True)
		Return
	EndIf
	If bWaitingSkill
		If HasOutpostEngineeringSkill()
			ElSecretoDeVasco_AcademyController acad = GetAcademyController()
			If acad && acad.IsAcademyActive()
				bEvaluatingSupply = False
				acad.CheckSkillGraduation()
				Return
			EndIf
			bWaitingSkill = False
			If ResearchQuest
				ResearchQuest.SetObjectiveCompleted(5, True)
			EndIf
			Actor vasco = GetVascoActor()
			Topic topSkillDone = Game.GetFormFromFile(0x00000A6F, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(vasco, topSkillDone, True)
			WaitForVascoLineInStage(vasco, 110, 14.0)
			If !IsManufacturing1Researched()
				ActivateAct2ResearchMission(True, !HasMaterialsForResearch1())
			Else
				ClearAct2ResearchMission()
				bEvaluatingSupply = False
				EvaluateAct2Materials(110, True, True)
				Return
			EndIf
		EndIf
		bEvaluatingSupply = False
		Return
	EndIf
	If bWaitingResearchSupply
		If HasMaterialsForResearch1()
			bWaitingResearchSupply = False
			If SupplyQuest
				SupplyQuest.SetObjectiveDisplayed(15, False)
				SupplyQuest.SetActive(False)
			EndIf
			If ResearchQuest
				If ResearchQuest.GetStage() < 10
					ResearchQuest.SetStage(10)
				EndIf
				ResearchQuest.SetObjectiveDisplayed(5, False)
				ResearchQuest.SetObjectiveDisplayed(20, False)
				ResearchQuest.SetObjectiveDisplayed(21, False)
				ResearchQuest.SetObjectiveDisplayed(22, False)
				ResearchQuest.SetObjectiveDisplayed(10, True, True)
				ResearchQuest.SetActive(True)
			EndIf
			Topic topResReady = Game.GetFormFromFile(0x00000A73, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(GetVascoActor(), topResReady, True)
		EndIf
		bEvaluatingSupply = False
		Return
	EndIf
	bEvaluatingSupply = False
EndFunction

Bool Function IsTrackedAct2Resource(Form akBaseItem)
	If !akBaseItem
		Return False
	EndIf
	ResolveRuntimeForms()
	Return akBaseItem == ResIron \
		|| akBaseItem == ResAluminum \
		|| akBaseItem == ResBeryllium \
		|| akBaseItem == ResTungsten \
		|| akBaseItem == ResSealant \
		|| akBaseItem == ResAdaptiveFrame \
		|| akBaseItem == ResZeroWire \
		|| akBaseItem == ResTitanium \
		|| (ResCopperRuntime && akBaseItem == ResCopperRuntime)
EndFunction

Function ScheduleReactiveShortageCheck(Float afDelay = 0.8)
	If bAdvancingStage || bMenuBusy || bIntroBusy || bWaitingSupply || bWaitingResearch || bEvaluatingSupply
		Return
	EndIf
	Int st = GetStage()
	If st == 50 || st == 60 || st == 90 || st == 110 || st == 112
		StartTimer(afDelay, TimerShortageCheck)
	EndIf
EndFunction

Function CheckReactiveAct2Shortage()
	If bAdvancingStage || bMenuBusy || bIntroBusy || bWaitingSupply || bWaitingResearch || bEvaluatingSupply
		Return
	EndIf
	Actor pShort = Game.GetPlayer()
	If Utility.IsGameMenuPaused() || (pShort && pShort.GetSitState() != 0)
		Return
	EndIf
	Int st = GetStage()
	If st == 110 && !IsManufacturing1Researched()
		bEvaluatingSupply = True
		ActivateAct2ResearchMission(True, True)
		bEvaluatingSupply = False
		Return
	EndIf
	If (st == 50 || st == 60 || st == 90 || st == 110 || st == 112) && !HasMaterialsForAct2Stage(st)
		bEvaluatingSupply = True
		ActivateAct2SupplyMission(st, True, True)
		bEvaluatingSupply = False
	EndIf
EndFunction

Function EvaluateAct2Materials(Int aiStage, Bool abAnnounce, Bool abShowPopup = True)
	If bEvaluatingSupply
		Return
	EndIf
	bEvaluatingSupply = True
	CancelTimer(TimerShortageCheck)
	If aiStage == 110 && !IsManufacturing1Researched()
		ActivateAct2ResearchMission(abShowPopup, abAnnounce)
		bEvaluatingSupply = False
		Return
	EndIf
	If HasMaterialsForAct2Stage(aiStage)
		ClearAct2SupplyMission()
		SetObjectiveDisplayed(aiStage, True, True)
		Self.SetActive(True)
		If abAnnounce
			PlayAct2StageBriefing(aiStage)
		EndIf
		bEvaluatingSupply = False
		Return
	EndIf
	ActivateAct2SupplyMission(aiStage, abShowPopup, abAnnounce)
	bEvaluatingSupply = False
EndFunction

Bool Function IsPlayerAtAct2Outpost(Int aiStage)
	Actor p = Game.GetPlayer()
	ObjectReference outpostRef = GetActiveOutpostForStage(aiStage)
	If !p || !outpostRef || p.IsInSpace() || p.IsInInterior() || !outpostRef.Is3DLoaded()
		Return False
	EndIf
	Float d = p.GetDistance(outpostRef)
	Return d >= 0.0 && d < 220.0
EndFunction

Function CheckAct2OutpostReturnBriefing(Bool abForce = False)
	If PendingReturnBriefStage <= 0 || bWaitingSupply
		Return
	EndIf
	If GetStage() != PendingReturnBriefStage
		PendingReturnBriefStage = 0
		CancelTimer(TimerReturnOutpostPoll)
		Return
	EndIf
	If !abForce && !IsPlayerAtAct2Outpost(PendingReturnBriefStage)
		Return
	EndIf
	Int st = PendingReturnBriefStage
	PendingReturnBriefStage = 0
	CancelTimer(TimerReturnOutpostPoll)
	BringVascoCloseToPlayer(12.0)
	Utility.Wait(0.5)
	PlayAct2StageBriefing(st)
EndFunction

Function CheckAct2SupplyResolved()
	If !bWaitingSupply || bEvaluatingSupply
		Return
	EndIf
	bEvaluatingSupply = True
	Int st = GetStage()
	If PausedSupplyStage > 0 && st != PausedSupplyStage
		ClearAct2SupplyMission()
		bEvaluatingSupply = False
		Return
	EndIf
	If HasMaterialsForAct2Stage(st)
		Bool buildingsDone = AreStageBuildingsComplete(st)
		ClearAct2SupplyMission()
		SetObjectiveDisplayed(st, True, True)
		Self.SetActive(True)
		If buildingsDone
			bEvaluatingSupply = False
			Return
		EndIf
		PendingReturnBriefStage = st
		Topic topResume = Game.GetFormFromFile(0x00000A68, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), topResume, True)
		If IsPlayerAtAct2Outpost(st)
			Utility.Wait(8.5)
			CheckAct2OutpostReturnBriefing(True)
		Else
			StartTimer(2.0, TimerReturnOutpostPoll)
		EndIf
	EndIf
	bEvaluatingSupply = False
EndFunction

Function ReplayAct2StepVoice()
	If bReplayBusy || bIntroBusy
		Return
	EndIf
	bReplayBusy = True
	Actor vasco = GetVascoActor()
	Int st = GetStage()
	BringVascoCloseToPlayer(6.0)
	Utility.Wait(0.25)

	If st <= 20
		SpeakLine(vasco, TopVascoA2ViajeKurtz, True)
	ElseIf st == 30
		SpeakLine(vasco, TopVascoA2KurtzOrbita, True)
	ElseIf st == 40
		SpeakLine(vasco, TopVascoA2KurtzAterrizado, True)
	ElseIf st == 50
		SpeakLine(vasco, TopVascoA2KurtzExtraccion, True)
	ElseIf st == 60
		If TopVascoA2CargoLinkIntro
			SpeakLine(vasco, TopVascoA2CargoLinkIntro, True)
			If !WaitForVascoLineInStage(vasco, 60, 23.0)
				bReplayBusy = False
				Return
			EndIf
		EndIf
		SpeakLine(vasco, TopVascoA2CargoLinkCajas, True)
	ElseIf st == 70
		SpeakLine(vasco, TopVascoA2ViajeZamka, True)
	ElseIf st == 80
		SpeakLine(vasco, TopVascoA2ZamkaAterrizado, True)
	ElseIf st == 90
		SpeakLine(vasco, TopVascoA2ZamkaBase, True)
	ElseIf st == 100
		SpeakLine(vasco, TopVascoA2ConectarRuta, True)
	ElseIf st == 110
		If bWaitingSkill || (!IsManufacturing1Researched() && !HasOutpostEngineeringSkill())
			PlayVascoSkillLesson()
		ElseIf bWaitingResearchSupply || (!IsManufacturing1Researched() && !HasMaterialsForResearch1())
			Topic topPauseResMats = Game.GetFormFromFile(0x00000A70, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(vasco, topPauseResMats, True)
		ElseIf !IsManufacturing1Researched()
			Topic topPauseRes = Game.GetFormFromFile(0x00000A6A, "ElSecretoDeVasco.esm") as Topic
			SpeakLine(vasco, topPauseRes, True)
		Else
			SpeakLine(vasco, TopVascoA2FabricadorIntro, True)
		EndIf
	ElseIf st == 112
		If bHealed112MissingBuilder && !bZamkaHasBuilder
			SpeakLine(vasco, TopVascoA2FabricadorIntro, True)
		Else
			SpeakLine(vasco, TopVascoA2FabricadorEnlaces, True)
		EndIf
	ElseIf st == 114
		Topic topConectar = Game.GetFormFromFile(0x00000A74, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(vasco, topConectar, True)
	ElseIf st == 115
		SpeakLine(vasco, TopVascoA2ProduccionEspera, True)
	Else
		If vasco && TopVascoA2CompletadoA
			SpeakLine(vasco, TopVascoA2CompletadoA, True)
			Utility.Wait(11.5)
		EndIf
		If vasco && TopVascoA2AdelantoA3
			SpeakLine(vasco, TopVascoA2AdelantoA3, True)
		EndIf
	EndIf

	bReplayBusy = False
EndFunction

Bool Function ShouldCloseTransceiver()
	Return bCloseTransceiverNow
EndFunction

Function ShowAct2StepDetail()
	Int st = GetStage()
	Int btn = 1
	If st <= 20
		btn = MsgAct2Step20Detail.Show()
	ElseIf st == 30
		btn = MsgAct2Step30Detail.Show()
	ElseIf st == 40
		btn = MsgAct2Step40Detail.Show()
	ElseIf st == 50
		btn = MsgAct2Step50Detail.Show()
	ElseIf st == 60
		btn = MsgAct2Step60Detail.Show()
	ElseIf st == 70
		btn = MsgAct2Step70Detail.Show()
	ElseIf st == 80
		btn = MsgAct2Step80Detail.Show()
	ElseIf st == 90
		btn = MsgAct2Step90Detail.Show()
	ElseIf st == 100
		btn = MsgAct2Step100Detail.Show()
	ElseIf st == 110
		If bWaitingSkill || (!IsManufacturing1Researched() && !HasOutpostEngineeringSkill())
			If ShowSkillRequirementMessage()
				bPendingSkillLesson = True
				bCloseTransceiverNow = True
			EndIf
		ElseIf bWaitingResearchSupply || (!IsManufacturing1Researched() && !HasMaterialsForResearch1())
			If ShowResearchSupplyMessage()
				bCloseTransceiverNow = True
			EndIf
		ElseIf !IsManufacturing1Researched()
			If ShowResearchRequirementMessage()
				bCloseTransceiverNow = True
			EndIf
		Else
			btn = MsgAct2Step110Detail.Show()
		EndIf
	ElseIf st == 112
		If bHealed112MissingBuilder && !bZamkaHasBuilder
			btn = MsgAct2Step110Detail.Show()
		Else
			Message m112Det = Game.GetFormFromFile(0x00000A81, "ElSecretoDeVasco.esm") as Message
			If m112Det
				btn = m112Det.Show()
			EndIf
		EndIf
	ElseIf st == 114
		Message m114Det = Game.GetFormFromFile(0x00000A82, "ElSecretoDeVasco.esm") as Message
		If m114Det
			btn = m114Det.Show()
		EndIf
	ElseIf st == 115
		ShowAct2ProductionDiagnostic(True)
		Return
	Else
		btn = MsgAct2Complete.Show()
	EndIf
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Int Function ShowFaultDiagnosticMessage(Int aiFault)
	If aiFault == 1
		Message m = Game.GetFormFromFile(0x00000A86, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagDamaged as Float)
		EndIf
	ElseIf aiFault == 2
		Message m = Game.GetFormFromFile(0x00000A87, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(fDiagPowGen, fDiagPowReq)
		EndIf
	ElseIf aiFault == 3
		Message m = Game.GetFormFromFile(0x00000A88, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(fDiagPowGen, fDiagPowReq, iDiagHarvStopped as Float, iDiagBldStopped as Float)
		EndIf
	ElseIf aiFault == 4
		Message m = Game.GetFormFromFile(0x00000A89, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagTotalHarv as Float)
		EndIf
	ElseIf aiFault == 5
		Message m = Game.GetFormFromFile(0x00000A8A, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagHarvFe as Float, fDiagSolidWeight)
		EndIf
	ElseIf aiFault == 6
		Message m = Game.GetFormFromFile(0x00000A8B, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagCargoOutFe as Float, iDiagTransferFe as Float, fDiagSolidWeight)
		EndIf
	ElseIf aiFault == 7
		Message m = Game.GetFormFromFile(0x00000A8C, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagCargoPaired as Float, iDiagCargoFueledStalled as Float)
		EndIf
	ElseIf aiFault == 8
		Message m = Game.GetFormFromFile(0x00000A8D, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagKurtzOutAl as Float, iDiagKurtzInAl as Float, iDiagShipAl as Float, iDiagCargoInAl as Float)
		EndIf
	ElseIf aiFault == 9
		Message m = Game.GetFormFromFile(0x00000A95, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagFramesEscaped as Float, iDiagFramesOut as Float)
		EndIf
	ElseIf aiFault == 10
		Message m = Game.GetFormFromFile(0x00000A8E, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(iDiagCargoInAl as Float, iDiagSolidFe as Float)
		EndIf
	Else
		Message m = Game.GetFormFromFile(0x00000A90, "ElSecretoDeVasco.esm") as Message
		If m
			Return m.Show(fDiagPowGen, fDiagPowReq, iDiagIronHarv as Float, iDiagHarvFe as Float, iDiagCargoInAl as Float)
		EndIf
	EndIf
	Return 1
EndFunction

Function ShowAct2ProductionDiagnostic(Bool abShowFaultFirst = True)
	ResolveRuntimeForms()
	Bool prevBusy = bMenuBusy
	bMenuBusy = True
	ObjectReference zamkaRef = EnsureZamkaOutpostRef()
	Bool showFault = abShowFaultFirst
	Bool bDiagLoop = True
	Bool bPlayAssistVoice = False
	Int[] assistStats = new Int[3]
	Message mDiag = Game.GetFormFromFile(0x00000A85, "ElSecretoDeVasco.esm") as Message
	Message mAssistRes = Game.GetFormFromFile(0x00000A8F, "ElSecretoDeVasco.esm") as Message

	While bDiagLoop
		Int fault = DiagnoseZamkaLine(zamkaRef)
		If iDiagFramesOut >= 1
			CheckZamkaProduction()
			bCloseTransceiverNow = True
			bDiagLoop = False
		ElseIf showFault
			Int fBtn = ShowFaultDiagnosticMessage(fault)
			Bool hasAssist = (fault == 1 || fault == 3 || fault == 5 || fault == 6 || fault == 9 || fault == 10 || fault == 11)
			If hasAssist
				If fBtn == 0
					VascoAssistRepairAndLinkZamka(assistStats)
					bPlayAssistVoice = True
					If mAssistRes
						Int aBtn = mAssistRes.Show(assistStats[0] as Float, assistStats[1] as Float, assistStats[2] as Float)
						If aBtn == 0
							showFault = False
						Else
							bCloseTransceiverNow = True
							bDiagLoop = False
						EndIf
					Else
						bCloseTransceiverNow = True
						bDiagLoop = False
					EndIf
				ElseIf fBtn == 1
					showFault = False
				Else
					bCloseTransceiverNow = True
					bDiagLoop = False
				EndIf
			Else
				If fBtn == 0
					showFault = False
				Else
					bCloseTransceiverNow = True
					bDiagLoop = False
				EndIf
			EndIf
		Else
			If mDiag
				Int totalBadMachines = iDiagDamaged + iDiagHarvStopped + iDiagBldStopped
				Int btn = mDiag.Show( \
					fDiagPowGen, \
					fDiagPowReq, \
					totalBadMachines as Float, \
					iDiagHarvFe as Float, \
					iDiagSolidFe as Float, \
					iDiagKurtzOutAl as Float, \
					iDiagCargoInAl as Float, \
					iDiagFramesOut as Float, \
					iDiagFramesEscaped as Float \
				)
				If btn == 0
					VascoAssistRepairAndLinkZamka(assistStats)
					bPlayAssistVoice = True
					If mAssistRes
						Int aBtn2 = mAssistRes.Show(assistStats[0] as Float, assistStats[1] as Float, assistStats[2] as Float)
						If aBtn2 == 0
							showFault = False
						Else
							bCloseTransceiverNow = True
							bDiagLoop = False
						EndIf
					Else
						bCloseTransceiverNow = True
						bDiagLoop = False
					EndIf
				ElseIf btn == 1
					showFault = True
				Else
					bCloseTransceiverNow = True
					bDiagLoop = False
				EndIf
			ElseIf MsgAct2Step115Detail
				If MsgAct2Step115Detail.Show() == 0
					bCloseTransceiverNow = True
				EndIf
				bDiagLoop = False
			Else
				bDiagLoop = False
			EndIf
		EndIf
	EndWhile

	bMenuBusy = prevBusy
	If bPlayAssistVoice && GetStage() == 115
		Topic topAssist = Game.GetFormFromFile(0x00000A79, "ElSecretoDeVasco.esm") as Topic
		SpeakLine(GetVascoActor(), topAssist, True)
	EndIf
EndFunction

Function ShowAct2SupplyCounts()
	ObjectReference outpostRef = GetActiveOutpostForStage(GetStage())
	Int btn = MsgAct2SupplyCheck.Show( \
		GetTotalCount(ResAluminum, outpostRef) as Float, \
		GetTotalCount(ResIron, outpostRef) as Float, \
		GetTotalCount(ResBeryllium, outpostRef) as Float, \
		GetTotalCount(ResTungsten, outpostRef) as Float, \
		GetTotalCount(ResZeroWire, outpostRef) as Float, \
		GetTotalCount(ResTitanium, outpostRef) as Float, \
		GetTotalCount(ResSealant, outpostRef) as Float, \
		GetTotalCount(ResAdaptiveFrame, outpostRef) as Float \
	)
	If btn == 0
		bCloseTransceiverNow = True
	EndIf
EndFunction

Function OpenAct2RecipesSubmenu()
	Bool bSub = True
	While bSub
		Int btn = MsgAct2RecipeMenu.Show()
		Int leafBtn = 1
		If btn == 0
			leafBtn = MsgAct2RecipeCargoLink.Show()
		ElseIf btn == 1
			leafBtn = MsgAct2RecipeBuilder.Show()
		ElseIf btn == 2
			leafBtn = MsgAct2RecipeWarehouse.Show()
		ElseIf btn == 3
			leafBtn = MsgAct2RecipeExotic.Show()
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

Function OpenAct2TransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	ElSecretoDeVasco_AcademyController acad = GetAcademyController()
	If acad && (bWaitingSkill || (GetStage() == 110 && acad.IsAcademyActive()))
		acad.OpenAcademyTransceiverMenu()
		Return
	EndIf
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && act3.GetStage() >= 20
		act3.OpenAct3TransceiverMenu()
		Return
	EndIf
	bMenuBusy = True
	bCloseTransceiverNow = False
	bPendingSkillLesson = False
	PendingMatVoiceTopic = None

	If GetStage() >= 120 && act3
		Message readyA3 = Game.GetFormFromFile(0x00000D01, "ElSecretoDeVasco.esm") as Message
		If readyA3
			Bool bReadyA3Loop = True
			While bReadyA3Loop
				Int rbtn = readyA3.Show()
				If rbtn == 0
					bReadyA3Loop = False
					bMenuBusy = False
					act3.StartAct3WithVasco()
					Return
				ElseIf rbtn == 1
					ShowAct2StepDetail()
					If bPendingSkillLesson
						bPendingSkillLesson = False
						bReadyA3Loop = False
						bMenuBusy = False
						PlayVascoSkillLesson()
						Return
					ElseIf PendingMatVoiceTopic
						bReadyA3Loop = False
						bMenuBusy = False
						PlayPendingMaterialVoice()
						Return
					ElseIf bCloseTransceiverNow
						bReadyA3Loop = False
					EndIf
				ElseIf rbtn == 2
					bReadyA3Loop = False
					bMenuBusy = False
					ReplayAct2StepVoice()
					Return
				ElseIf rbtn == 3
					ShowAct2SupplyCounts()
					If bCloseTransceiverNow
						bReadyA3Loop = False
					EndIf
				ElseIf rbtn == 4
					If OpenMaterialLookupSubmenu()
						bReadyA3Loop = False
						bMenuBusy = False
						PlayPendingMaterialVoice()
						Return
					ElseIf bCloseTransceiverNow
						bReadyA3Loop = False
					EndIf
				ElseIf rbtn == 5
					OpenAct2RecipesSubmenu()
					If bCloseTransceiverNow
						bReadyA3Loop = False
					EndIf
				ElseIf rbtn == 6
					Actor vascoR = GetVascoActor()
					If vascoR
						vascoR.StopCombat()
					EndIf
					BringVascoCloseToPlayer(4.0)
					SyncVascoFollowAlias()
					MsgVascoCalled.Show()
					bReadyA3Loop = False
				Else
					bReadyA3Loop = False
				EndIf
			EndWhile
			bMenuBusy = False
			Return
		EndIf
	EndIf

	Bool bLoop = True
	While bLoop
		Int btn = MsgAct2TransceiverMenu.Show()
		If btn == 0
			ShowAct2StepDetail()
			If bPendingSkillLesson
				bPendingSkillLesson = False
				bLoop = False
				bMenuBusy = False
				PlayVascoSkillLesson()
				Return
			ElseIf PendingMatVoiceTopic
				bLoop = False
				bMenuBusy = False
				PlayPendingMaterialVoice()
				Return
			ElseIf bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 1
			bLoop = False
			bMenuBusy = False
			ReplayAct2StepVoice()
			Return
		ElseIf btn == 2
			Int st = GetStage()
			If st == 110 && !IsManufacturing1Researched()
				If ActivateAct2ResearchMission(True, False)
					bLoop = False
					bMenuBusy = False
					PlayPendingMaterialVoice()
					Return
				Else
					bLoop = False
				EndIf
			ElseIf (st == 50 || st == 60 || st == 90 || st == 110 || st == 112) && !HasMaterialsForAct2Stage(st)
				If ActivateAct2SupplyMission(st, True, False)
					bLoop = False
					bMenuBusy = False
					PlayPendingMaterialVoice()
					Return
				Else
					bLoop = False
				EndIf
			ElseIf st == 115
				ShowAct2ProductionDiagnostic(False)
				If bCloseTransceiverNow
					bLoop = False
				EndIf
			Else
				ShowAct2SupplyCounts()
				If bCloseTransceiverNow
					bLoop = False
				EndIf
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
			OpenAct2RecipesSubmenu()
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
