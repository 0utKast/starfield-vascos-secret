Scriptname ElSecretoDeVasco_Rank2Controller extends Quest
{Subrama jugable Academia Pionero II: Habitat de 5 estructuras (desafio Ingenieria de puestos Rango 2) + encargos rotativos de EXP hasta desbloquear Rango 2.}

Quest Property Act3Quest Auto Mandatory
ReferenceAlias Property Alias_Vasco Auto Mandatory
ReferenceAlias Property Alias_AndraphonOutpost Auto Mandatory
MiscObject Property ItemCredits Auto Mandatory

Bool bRank2Active = False
Bool bRank2Done = False
Bool bStartingSubbranch = False
Bool bGraduating = False
Bool bMenuBusy = False
Bool bReplayBusy = False
Bool bCloseMenuNow = False
Bool bBriefedOnAndraphon = False
Bool bSpokeMidway = False
Bool bInWorkshopMode = False

Int iContractType = 1
Int iContractProg = 0
Int iContractsCompleted = 0
Form[] PlacedStructureBases
SpaceshipReference LastRegisteredShip = None

Int TimerRank2Poll = 90

; Formas de runtime (Starfield.esm + ElSecretoDeVasco.esm)
ConditionForm CondOutpostEngRank2 = None
Form ResAluminum = None
Form ResLead = None
Form ResSealant = None
Form ResIron = None
Form FormOutpostBeacon = None

Keyword KwdHarvesters = None
Keyword KwdPower = None
Keyword KwdOutpostPowerObj = None
Keyword KwdCargoLinkFueled = None
Keyword KwdCrewStation = None
Keyword KwdTurret = None
Keyword KwdSecurityBot = None
Keyword KwdStorage = None
Keyword KwdCrafting = None
Keyword KwdFurniture = None
Keyword KwdDecorations = None
Keyword KwdDisplays = None
Keyword KwdBuilders = None
Keyword KwdMisc = None
Keyword KwdMiscInt = None
Keyword KwdLights = None

Keyword KwdStruct = None
Keyword KwdAirlockGen = None
Keyword KwdAirlockInd = None
Keyword KwdHallway = None
Keyword KwdHabSmall = None
Keyword KwdHabHexSm = None
Keyword KwdHabHexLg = None
Keyword KwdHabRndSm = None

Keyword KwdInorgCommon = None
Keyword KwdInorgUncommon = None
Keyword KwdInorgRare = None
Keyword KwdSolid = None
Keyword KwdGas = None
Keyword KwdLiquid = None
Keyword KwdOrganic = None

Form[] KnownStructPKINs

Event OnInit()
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	RegisterRank2Events()
	If IsRank2SubbranchActive()
		SyncRank2State()
	EndIf
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	bMenuBusy = False
	bReplayBusy = False
	bStartingSubbranch = False
	bGraduating = False
	bInWorkshopMode = False
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	RegisterRank2Events()
	If IsRank2SubbranchActive()
		SyncRank2State()
	EndIf
EndEvent

ElSecretoDeVasco_Act3Controller Function GetAct3Controller()
	Return Act3Quest as ElSecretoDeVasco_Act3Controller
EndFunction

Actor Function GetVascoActor()
	Actor v = Alias_Vasco.GetActorReference()
	If !v
		ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
		If act3
			v = act3.GetVascoActor()
		EndIf
	EndIf
	If !v
		ActorBase vb = Game.GetFormFromFile(0x000057BB, "Starfield.esm") as ActorBase
		If vb
			v = vb.GetUniqueActor()
		EndIf
	EndIf
	If v && Alias_Vasco && Alias_Vasco.GetActorReference() != v
		Alias_Vasco.ForceRefTo(v)
	EndIf
	Return v
EndFunction

Message Function GetRank2Message(Int aiLocalFormId)
	Return Game.GetFormFromFile(aiLocalFormId, "ElSecretoDeVasco.esm") as Message
EndFunction

Topic Function GetRank2Topic(Int aiLocalFormId)
	Return Game.GetFormFromFile(aiLocalFormId, "ElSecretoDeVasco.esm") as Topic
EndFunction

Bool Function IsRank2SubbranchActive()
	Int st = GetStage()
	Return !bRank2Done && (bRank2Active || (st >= 10 && st < 30))
EndFunction

Bool Function IsRank2SubbranchDone()
	Return bRank2Done || GetStage() >= 30
EndFunction

Bool Function IsGraduating()
	Return bGraduating
EndFunction

Function SpeakVascoLine(Int aiTopicLocalId)
	Topic top = GetRank2Topic(aiTopicLocalId)
	If !top
		Return
	EndIf
	Actor v = GetVascoActor()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && v
		act3.SpeakLine(v, top, True)
	ElseIf v
		v.Say(top, None, True)
	EndIf
EndFunction

Function ResolveRuntimeForms()
	If !CondOutpostEngRank2
		CondOutpostEngRank2 = Game.GetFormFromFile(0x00000F80, "ElSecretoDeVasco.esm") as ConditionForm
	EndIf
	If !ResAluminum
		ResAluminum = Game.GetFormFromFile(0x0000557D, "Starfield.esm")
	EndIf
	If !ResLead
		ResLead = Game.GetFormFromFile(0x00005568, "Starfield.esm")
	EndIf
	If !ResSealant
		ResSealant = Game.GetFormFromFile(0x000055CC, "Starfield.esm")
	EndIf
	If !ResIron
		ResIron = Game.GetFormFromFile(0x0000556E, "Starfield.esm")
	EndIf
	If !FormOutpostBeacon
		FormOutpostBeacon = Game.GetFormFromFile(0x002C60E9, "Starfield.esm")
	EndIf

	If !KwdHarvesters
		KwdHarvesters = Game.GetFormFromFile(0x00008406, "Starfield.esm") as Keyword
	EndIf
	If !KwdPower
		KwdPower = Game.GetFormFromFile(0x0005A6DE, "Starfield.esm") as Keyword
	EndIf
	If !KwdOutpostPowerObj
		KwdOutpostPowerObj = Game.GetFormFromFile(0x00249B0E, "Starfield.esm") as Keyword
	EndIf
	If !KwdCargoLinkFueled
		KwdCargoLinkFueled = Game.GetFormFromFile(0x00269EE3, "Starfield.esm") as Keyword
	EndIf
	If !KwdCrewStation
		KwdCrewStation = Game.GetFormFromFile(0x0023826D, "Starfield.esm") as Keyword
	EndIf
	If !KwdTurret
		KwdTurret = Game.GetFormFromFile(0x001E6641, "Starfield.esm") as Keyword
	EndIf
	If !KwdSecurityBot
		KwdSecurityBot = Game.GetFormFromFile(0x001D9F5F, "Starfield.esm") as Keyword
	EndIf
	If !KwdStorage
		KwdStorage = Game.GetFormFromFile(0x0027319A, "Starfield.esm") as Keyword
	EndIf
	If !KwdCrafting
		KwdCrafting = Game.GetFormFromFile(0x002CFDE6, "Starfield.esm") as Keyword
	EndIf
	If !KwdFurniture
		KwdFurniture = Game.GetFormFromFile(0x002BE3B5, "Starfield.esm") as Keyword
	EndIf
	If !KwdDecorations
		KwdDecorations = Game.GetFormFromFile(0x00293ADF, "Starfield.esm") as Keyword
	EndIf
	If !KwdDisplays
		KwdDisplays = Game.GetFormFromFile(0x00397027, "Starfield.esm") as Keyword
	EndIf
	If !KwdBuilders
		KwdBuilders = Game.GetFormFromFile(0x002731A0, "Starfield.esm") as Keyword
	EndIf
	If !KwdMisc
		KwdMisc = Game.GetFormFromFile(0x0006D72D, "Starfield.esm") as Keyword
	EndIf
	If !KwdMiscInt
		KwdMiscInt = Game.GetFormFromFile(0x000E6A3E, "Starfield.esm") as Keyword
	EndIf
	If !KwdLights
		KwdLights = Game.GetFormFromFile(0x0028F890, "Starfield.esm") as Keyword
	EndIf

	If !KwdStruct
		KwdStruct = Game.GetFormFromFile(0x002A7578, "Starfield.esm") as Keyword
	EndIf
	If !KwdAirlockGen
		KwdAirlockGen = Game.GetFormFromFile(0x00178B0A, "Starfield.esm") as Keyword
	EndIf
	If !KwdAirlockInd
		KwdAirlockInd = Game.GetFormFromFile(0x002C8CBE, "Starfield.esm") as Keyword
	EndIf
	If !KwdHallway
		KwdHallway = Game.GetFormFromFile(0x002E7AF0, "Starfield.esm") as Keyword
	EndIf
	If !KwdHabSmall
		KwdHabSmall = Game.GetFormFromFile(0x001E8E1F, "Starfield.esm") as Keyword
	EndIf
	If !KwdHabHexSm
		KwdHabHexSm = Game.GetFormFromFile(0x001E8E1E, "Starfield.esm") as Keyword
	EndIf
	If !KwdHabHexLg
		KwdHabHexLg = Game.GetFormFromFile(0x001E8E1D, "Starfield.esm") as Keyword
	EndIf
	If !KwdHabRndSm
		KwdHabRndSm = Game.GetFormFromFile(0x001E8E1C, "Starfield.esm") as Keyword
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
		KwdOrganic = Game.GetFormFromFile(0x0029954B, "Starfield.esm") as Keyword
	EndIf

	If !PlacedStructureBases
		PlacedStructureBases = new Form[0]
	EndIf
	If !KnownStructPKINs || KnownStructPKINs.Length < 18
		KnownStructPKINs = new Form[18]
		KnownStructPKINs[0] = Game.GetFormFromFile(0x00051F54, "Starfield.esm")
		KnownStructPKINs[1] = Game.GetFormFromFile(0x00178AFC, "Starfield.esm")
		KnownStructPKINs[2] = Game.GetFormFromFile(0x002CBD19, "Starfield.esm")
		KnownStructPKINs[3] = Game.GetFormFromFile(0x002CF5EF, "Starfield.esm")
		KnownStructPKINs[4] = Game.GetFormFromFile(0x000DAE43, "Starfield.esm")
		KnownStructPKINs[5] = Game.GetFormFromFile(0x00178AF9, "Starfield.esm")
		KnownStructPKINs[6] = Game.GetFormFromFile(0x00178AFA, "Starfield.esm")
		KnownStructPKINs[7] = Game.GetFormFromFile(0x00178AFB, "Starfield.esm")
		KnownStructPKINs[8] = Game.GetFormFromFile(0x00178AFD, "Starfield.esm")
		KnownStructPKINs[9] = Game.GetFormFromFile(0x001C3870, "Starfield.esm")
		KnownStructPKINs[10] = Game.GetFormFromFile(0x0026B106, "Starfield.esm")
		KnownStructPKINs[11] = Game.GetFormFromFile(0x001E8E18, "Starfield.esm")
		KnownStructPKINs[12] = Game.GetFormFromFile(0x001E8E19, "Starfield.esm")
		KnownStructPKINs[13] = Game.GetFormFromFile(0x0027AFE1, "Starfield.esm")
		KnownStructPKINs[14] = Game.GetFormFromFile(0x001E8E17, "Starfield.esm")
		KnownStructPKINs[15] = Game.GetFormFromFile(0x0027AFF6, "Starfield.esm")
		KnownStructPKINs[16] = Game.GetFormFromFile(0x0027B053, "Starfield.esm")
		KnownStructPKINs[17] = Game.GetFormFromFile(0x0027B00F, "Starfield.esm")
	EndIf
EndFunction

Function SyncAndraphonOutpostAlias()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && act3.Alias_AndraphonOutpost
		ObjectReference andRef = act3.Alias_AndraphonOutpost.GetRef()
		If andRef && Alias_AndraphonOutpost && Alias_AndraphonOutpost.GetRef() != andRef
			Alias_AndraphonOutpost.ForceRefTo(andRef)
		EndIf
	EndIf
EndFunction

Function RegisterRank2Events()
	Actor p = Game.GetPlayer()
	If p
		RegisterForRemoteEvent(p, "OnPlayerLoadGame")
		RegisterForRemoteEvent(p, "OnLocationChange")
		RegisterForRemoteEvent(p, "OnExitShipInterior")
		RegisterForRemoteEvent(p, "OnHomeShipSet")
		RegisterForRemoteEvent(p, "OnPlayerCraftItem")
		RegisterForRemoteEvent(p, "OnPlayerModArmorWeapon")
		RegisterForRemoteEvent(p, "OnPlayerScannedObject")
		RegisterForRemoteEvent(p, "OnItemAdded")
		RegisterForRemoteEvent(p, "OnKill")
	EndIf
	If Alias_AndraphonOutpost
		RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopObjectPlaced")
		RegisterForRemoteEvent(Alias_AndraphonOutpost, "OnWorkshopMode")
	EndIf
	RegisterShipEvents(Game.GetPlayerHomeSpaceShip())
EndFunction

Function RegisterShipEvents(SpaceshipReference akShip)
	If LastRegisteredShip && LastRegisteredShip != akShip
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipScan")
	EndIf
	LastRegisteredShip = akShip
	If akShip
		RegisterForRemoteEvent(akShip, "OnShipScan")
	EndIf
EndFunction

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterShipEvents(akShip)
EndEvent

Bool Function HasRank2Now()
	ResolveRuntimeForms()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3 && act3.IsDefense1Researched()
		Return True
	EndIf
	Actor p = Game.GetPlayer()
	If p && CondOutpostEngRank2
		Return CondOutpostEngRank2.IsTrue(p, None)
	EndIf
	Return False
EndFunction

Bool Function IsKnownStructurePKIN(Form akBase)
	If !akBase || !KnownStructPKINs
		Return False
	EndIf
	Int i = 0
	While i < KnownStructPKINs.Length
		If KnownStructPKINs[i] == akBase
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Bool Function HasPositiveStructureKeyword(ObjectReference akRef)
	If !akRef
		Return False
	EndIf
	If (KwdStruct && akRef.HasKeyword(KwdStruct)) \
		|| (KwdAirlockGen && akRef.HasKeyword(KwdAirlockGen)) \
		|| (KwdAirlockInd && akRef.HasKeyword(KwdAirlockInd)) \
		|| (KwdHallway && akRef.HasKeyword(KwdHallway)) \
		|| (KwdHabSmall && akRef.HasKeyword(KwdHabSmall)) \
		|| (KwdHabHexSm && akRef.HasKeyword(KwdHabHexSm)) \
		|| (KwdHabHexLg && akRef.HasKeyword(KwdHabHexLg)) \
		|| (KwdHabRndSm && akRef.HasKeyword(KwdHabRndSm))
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsNonStructureRef(ObjectReference akRef)
	If !akRef
		Return True
	EndIf
	If (KwdHarvesters && akRef.HasKeyword(KwdHarvesters)) \
		|| (KwdPower && akRef.HasKeyword(KwdPower)) \
		|| (KwdOutpostPowerObj && akRef.HasKeyword(KwdOutpostPowerObj)) \
		|| (KwdCargoLinkFueled && akRef.HasKeyword(KwdCargoLinkFueled)) \
		|| (KwdCrewStation && akRef.HasKeyword(KwdCrewStation)) \
		|| (KwdTurret && akRef.HasKeyword(KwdTurret)) \
		|| (KwdSecurityBot && akRef.HasKeyword(KwdSecurityBot)) \
		|| (KwdStorage && akRef.HasKeyword(KwdStorage)) \
		|| (KwdCrafting && akRef.HasKeyword(KwdCrafting)) \
		|| (KwdFurniture && akRef.HasKeyword(KwdFurniture)) \
		|| (KwdDecorations && akRef.HasKeyword(KwdDecorations)) \
		|| (KwdDisplays && akRef.HasKeyword(KwdDisplays)) \
		|| (KwdBuilders && akRef.HasKeyword(KwdBuilders)) \
		|| (KwdMisc && akRef.HasKeyword(KwdMisc)) \
		|| (KwdMiscInt && akRef.HasKeyword(KwdMiscInt)) \
		|| (KwdLights && akRef.HasKeyword(KwdLights))
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsStructureRef(ObjectReference akRef)
	ResolveRuntimeForms()
	If !akRef || akRef.IsDisabled() || akRef.IsDeleted()
		Return False
	EndIf
	If Alias_AndraphonOutpost && akRef == Alias_AndraphonOutpost.GetRef()
		Return False
	EndIf
	Form baseObj = akRef.GetBaseObject()
	If !baseObj || (FormOutpostBeacon && baseObj == FormOutpostBeacon)
		Return False
	EndIf
	If IsKnownStructurePKIN(baseObj) || HasPositiveStructureKeyword(akRef)
		Return True
	EndIf
	If IsNonStructureRef(akRef)
		Return False
	EndIf
	Return True
EndFunction

Bool Function HasRecordedStructureBase(Form akBase)
	If !akBase || !PlacedStructureBases
		Return False
	EndIf
	Int i = 0
	While i < PlacedStructureBases.Length
		If PlacedStructureBases[i] == akBase
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function TryRecordStructureBase(Form akBase, Bool abNotify = True)
	ResolveRuntimeForms()
	If !akBase || !bRank2Active || GetStage() != 10
		Return
	EndIf
	If HasRecordedStructureBase(akBase)
		If abNotify
			Debug.Notification("That structure is already counted (" + PlacedStructureBases.Length + " / 5): choose another model from the Structures tab.")
		EndIf
		Return
	EndIf
	PlacedStructureBases.Add(akBase)
	Int countNow = PlacedStructureBases.Length
	If abNotify
		Debug.Notification("Andraphon Habitat (Rank 2 Challenge): " + countNow + " / 5 distinct structures (+75 XP)")
		Game.RewardPlayerXP(75, True)
	EndIf
	If countNow >= 5
		CompleteHabitatPhase()
		Return
	EndIf
	SyncObjectivesForCurrentStage()
	If countNow == 3 && abNotify && !bSpokeMidway
		bSpokeMidway = True
		SpeakVascoLine(0x00000F28)
	EndIf
EndFunction

Function ScanKeywordStructuresAtOutpost(ObjectReference akOutpost, Keyword akKwd)
	If !akOutpost || !akKwd || !akOutpost.Is3DLoaded()
		Return
	EndIf
	ObjectReference[] refs = akOutpost.FindAllReferencesWithKeyword(akKwd, 240.0)
	If !refs
		Return
	EndIf
	Int i = 0
	While i < refs.Length
		ObjectReference r = refs[i]
		If r && !r.IsDisabled() && !r.IsDeleted()
			TryRecordStructureBase(r.GetBaseObject(), False)
		EndIf
		i += 1
	EndWhile
EndFunction

Function ScanExistingStructuresAtOutpost()
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If !andRef || !andRef.Is3DLoaded() || GetStage() != 10
		Return
	EndIf
	Int i = 0
	While KnownStructPKINs && i < KnownStructPKINs.Length
		Form pk = KnownStructPKINs[i]
		If pk
			ObjectReference[] pRefs = andRef.FindAllReferencesOfType(pk, 240.0)
			If pRefs && pRefs.Length > 0
				TryRecordStructureBase(pk, False)
			EndIf
		EndIf
		i += 1
	EndWhile
	ScanKeywordStructuresAtOutpost(andRef, KwdStruct)
	ScanKeywordStructuresAtOutpost(andRef, KwdAirlockGen)
	ScanKeywordStructuresAtOutpost(andRef, KwdAirlockInd)
	ScanKeywordStructuresAtOutpost(andRef, KwdHallway)
	ScanKeywordStructuresAtOutpost(andRef, KwdHabSmall)
	ScanKeywordStructuresAtOutpost(andRef, KwdHabHexSm)
	ScanKeywordStructuresAtOutpost(andRef, KwdHabHexLg)
	ScanKeywordStructuresAtOutpost(andRef, KwdHabRndSm)
EndFunction

Function HideAllRank2Objectives()
	SetObjectiveDisplayed(10, False)
	SetObjectiveDisplayed(11, False)
	SetObjectiveDisplayed(12, False)
	SetObjectiveDisplayed(13, False)
	SetObjectiveDisplayed(14, False)
	SetObjectiveDisplayed(15, False)
	SetObjectiveDisplayed(16, False)
	SetObjectiveDisplayed(20, False)
	SetObjectiveDisplayed(21, False)
	SetObjectiveDisplayed(22, False)
	SetObjectiveDisplayed(23, False)
	SetObjectiveDisplayed(24, False)
EndFunction

Bool Function IsPlayerAtAndraphonOutpost()
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	Actor p = Game.GetPlayer()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	If !p || !act3 || !andRef || !andRef.Is3DLoaded()
		Return False
	EndIf
	If act3.IsPlayerInSpaceNow() || p.IsInInterior()
		Return False
	EndIf
	Return True
EndFunction

Bool Function HasFullHabitatKitMaterials()
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If !act3
		Return False
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()
	Return act3.GetTotalCount(ResAluminum, andRef) >= 25 \
		&& act3.GetTotalCount(ResLead, andRef) >= 17 \
		&& act3.GetTotalCount(ResSealant, andRef) >= 15 \
		&& act3.GetTotalCount(ResIron, andRef) >= 4
EndFunction

Function CheckAndraphonArrivalBriefing()
	If !bRank2Active || GetStage() != 10 || bBriefedOnAndraphon || bInWorkshopMode || bMenuBusy || Utility.IsGameMenuPaused()
		Return
	EndIf
	If !IsPlayerAtAndraphonOutpost()
		Return
	EndIf
	bBriefedOnAndraphon = True
	ScanExistingStructuresAtOutpost()
	If GetStage() != 10
		Return
	EndIf
	SyncObjectivesForCurrentStage()
	SpeakVascoLine(0x00000F27)
	Message mPlan = GetRank2Message(0x00000F87)
	If mPlan && !bInWorkshopMode && !Utility.IsGameMenuPaused()
		Int btnPlan = mPlan.Show()
		If btnPlan == 1
			OrderHabitatKitByRadio()
		ElseIf !HasFullHabitatKitMaterials()
			Debug.Notification("Tip: you are missing habitat kit materials; open the Transceiver to order them by radio.")
		EndIf
	EndIf
EndFunction

Function SyncObjectivesForCurrentStage()
	Int st = GetStage()
	HideAllRank2Objectives()
	If st == 10
		Int structCount = 0
		If PlacedStructureBases
			structCount = PlacedStructureBases.Length
		EndIf
		If bBriefedOnAndraphon || structCount > 0 || IsPlayerAtAndraphonOutpost()
			Int stepIdx = structCount
			If stepIdx > 4
				stepIdx = 4
			EndIf
			SetObjectiveDisplayed(12 + stepIdx, True, True)
		Else
			SetObjectiveDisplayed(10, True, True)
		EndIf
		SetObjectiveDisplayed(11, True, False)
		Self.SetActive(True)
	ElseIf st == 20
		SetObjectiveDisplayed(20, True, True)
		Int cObj = 20 + iContractType
		SetObjectiveDisplayed(cObj, True, True)
		SetObjectiveDisplayed(24, True, False)
		Self.SetActive(True)
	Else
		Self.SetActive(False)
	EndIf
EndFunction

Function StartRank2Subbranch(Bool abSpeak = True)
	If bRank2Done || bRank2Active || bStartingSubbranch
		Return
	EndIf
	bStartingSubbranch = True
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	RegisterRank2Events()
	If HasRank2Now()
		bStartingSubbranch = False
		GraduateRank2()
		Return
	EndIf

	bRank2Active = True
	SetStage(10)
	ScanExistingStructuresAtOutpost()
	If GetStage() == 10
		SyncObjectivesForCurrentStage()
		StartTimer(2.0, TimerRank2Poll)
		If IsPlayerAtAndraphonOutpost() && !bInWorkshopMode && !Utility.IsGameMenuPaused()
			CheckAndraphonArrivalBriefing()
		ElseIf abSpeak && !Utility.IsGameMenuPaused()
			SpeakVascoLine(0x00000F23)
		EndIf
	EndIf
	bStartingSubbranch = False
EndFunction

Function SyncRank2State()
	If bRank2Done || GetStage() >= 30
		bRank2Active = False
		HideAllRank2Objectives()
		CancelTimer(TimerRank2Poll)
		Return
	EndIf
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	RegisterRank2Events()
	If HasRank2Now()
		GraduateRank2()
		Return
	EndIf
	If GetStage() == 10
		ScanExistingStructuresAtOutpost()
	EndIf
	If IsRank2SubbranchActive()
		bRank2Active = True
		SyncObjectivesForCurrentStage()
		StartTimer(2.0, TimerRank2Poll)
		If GetStage() == 10 && !bBriefedOnAndraphon
			CheckAndraphonArrivalBriefing()
		EndIf
	EndIf
EndFunction

Function CompleteHabitatPhase()
	If GetStage() != 10 || bGraduating
		Return
	EndIf
	SetObjectiveCompleted(10, True)
	SetObjectiveDisplayed(10, False)
	SetObjectiveDisplayed(11, False)
	SetObjectiveDisplayed(12, False)
	SetObjectiveDisplayed(13, False)
	SetObjectiveDisplayed(14, False)
	SetObjectiveDisplayed(15, False)
	SetObjectiveDisplayed(16, False)
	Game.RewardPlayerXP(600, True)
	Actor p = Game.GetPlayer()
	If p && ItemCredits
		p.AddItem(ItemCredits, 2000, False)
	EndIf
	If HasRank2Now()
		GraduateRank2()
		Return
	EndIf
	iContractType = 1
	iContractProg = 0
	SetStage(20)
	SyncObjectivesForCurrentStage()
	StartTimer(2.0, TimerRank2Poll)
	SpeakVascoLine(0x00000F24)
EndFunction

Function SkipToPhase2FromMenu()
	If GetStage() != 10 || bGraduating
		Return
	EndIf
	SetObjectiveDisplayed(10, False)
	SetObjectiveDisplayed(11, False)
	SetObjectiveDisplayed(12, False)
	SetObjectiveDisplayed(13, False)
	SetObjectiveDisplayed(14, False)
	SetObjectiveDisplayed(15, False)
	SetObjectiveDisplayed(16, False)
	iContractType = 1
	iContractProg = 0
	SetStage(20)
	SyncObjectivesForCurrentStage()
	StartTimer(2.0, TimerRank2Poll)
EndFunction

Int Function GetCurrentContractTarget()
	If iContractType == 1
		Return 10
	ElseIf iContractType == 2
		Return 4
	EndIf
	Return 12
EndFunction

Function CompleteRotatingContract()
	If GetStage() != 20 || bGraduating
		Return
	EndIf
	iContractsCompleted += 1
	Game.RewardPlayerXP(500, True)
	Actor p = Game.GetPlayer()
	If p && ItemCredits
		p.AddItem(ItemCredits, 1000, False)
	EndIf
	If HasRank2Now()
		GraduateRank2()
		Return
	EndIf
	Int oldObj = 20 + iContractType
	SetObjectiveDisplayed(oldObj, False)
	iContractType += 1
	If iContractType > 3
		iContractType = 1
	EndIf
	iContractProg = 0
	Int newObj = 20 + iContractType
	SetObjectiveDisplayed(newObj, True, True)
	Self.SetActive(True)
	SpeakVascoLine(0x00000F25)
EndFunction

Function GraduateRank2()
	If bGraduating || bRank2Done
		Return
	EndIf
	bGraduating = True
	CancelTimer(TimerRank2Poll)

	SetObjectiveCompleted(10, True)
	SetObjectiveDisplayed(11, False)
	SetObjectiveDisplayed(12, False)
	SetObjectiveDisplayed(13, False)
	SetObjectiveDisplayed(14, False)
	SetObjectiveDisplayed(15, False)
	SetObjectiveDisplayed(16, False)
	SetObjectiveCompleted(20, True)
	SetObjectiveDisplayed(21, False)
	SetObjectiveDisplayed(22, False)
	SetObjectiveDisplayed(23, False)
	SetObjectiveDisplayed(24, False)
	SetStage(30)
	CompleteQuest()
	Self.SetActive(False)

	Game.RewardPlayerXP(500, True)
	Actor p = Game.GetPlayer()
	If p && ItemCredits
		p.AddItem(ItemCredits, 1500, False)
	EndIf

	SpeakVascoLine(0x00000F26)
	Actor vGrad = GetVascoActor()
	Utility.Wait(0.8)
	Int wg = 0
	While vGrad && vGrad.IsTalking() && wg < 64
		Utility.Wait(0.25)
		wg += 1
	EndWhile
	Utility.Wait(0.35)

	bRank2Active = False
	bRank2Done = True
	bGraduating = False

	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	If act3
		act3.OnRank2SubbranchCompleted()
	EndIf
EndFunction

Event OnTimer(Int aiTimerID)
	If aiTimerID == TimerRank2Poll
		If !IsRank2SubbranchActive()
			Return
		EndIf
		If HasRank2Now()
			GraduateRank2()
			Return
		EndIf
		If GetStage() == 10
			ScanExistingStructuresAtOutpost()
			If !bBriefedOnAndraphon
				CheckAndraphonArrivalBriefing()
			EndIf
		EndIf
		If IsRank2SubbranchActive()
			StartTimer(2.0, TimerRank2Poll)
		EndIf
	EndIf
EndEvent

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	CheckAndraphonArrivalBriefing()
EndEvent

Event Actor.OnExitShipInterior(Actor akSender, ObjectReference akShip)
	CheckAndraphonArrivalBriefing()
EndEvent

Event ReferenceAlias.OnWorkshopMode(ReferenceAlias akSender, Bool aStart)
	bInWorkshopMode = aStart
EndEvent

Event ReferenceAlias.OnWorkshopObjectPlaced(ReferenceAlias akSender, ObjectReference akReference)
	If !bRank2Active || GetStage() != 10
		Return
	EndIf
	If IsStructureRef(akReference)
		TryRecordStructureBase(akReference.GetBaseObject(), True)
	Else
		Int countNow = 0
		If PlacedStructureBases
			countNow = PlacedStructureBases.Length
		EndIf
		Debug.Notification("That module is not from the 'Structures' tab (progress: " + countNow + " / 5).")
	EndIf
EndEvent

Event Actor.OnPlayerCraftItem(Actor akSender, ObjectReference akBench, Location akLocation, Form akCreatedItem)
	If !bRank2Active || GetStage() != 20 || iContractType != 1
		Return
	EndIf
	iContractProg += 1
	Debug.Notification("XP Assignment 1/3 (Industry): " + iContractProg + " / 10")
	If iContractProg >= 10
		CompleteRotatingContract()
	EndIf
EndEvent

Event Actor.OnPlayerModArmorWeapon(Actor akSender, Form akBaseObject, ObjectMod akModBaseObject)
	If !bRank2Active || GetStage() != 20 || iContractType != 1
		Return
	EndIf
	iContractProg += 2
	If iContractProg > 10
		iContractProg = 10
	EndIf
	Debug.Notification("XP Assignment 1/3 (Workshop): " + iContractProg + " / 10")
	If iContractProg >= 10
		CompleteRotatingContract()
	EndIf
EndEvent

Event Actor.OnPlayerScannedObject(Actor akSender, ObjectReference akScannedRef)
	If !bRank2Active || GetStage() != 20 || iContractType != 2
		Return
	EndIf
	iContractProg += 1
	Debug.Notification("XP Assignment 2/3 (Scanning): " + iContractProg + " / 4")
	If iContractProg >= 4
		CompleteRotatingContract()
	EndIf
EndEvent

Event SpaceshipReference.OnShipScan(SpaceshipReference akSender, Location aPlanet, ObjectReference[] aMarkersArray)
	If !bRank2Active || GetStage() != 20 || iContractType != 2
		Return
	EndIf
	iContractProg += 1
	Debug.Notification("XP Assignment 2/3 (Star scanning): " + iContractProg + " / 4")
	If iContractProg >= 4
		CompleteRotatingContract()
	EndIf
EndEvent

Bool Function IsExtractableResourceForm(Form akBaseItem)
	If !akBaseItem
		Return False
	EndIf
	Return (KwdInorgCommon && akBaseItem.HasKeyword(KwdInorgCommon)) \
		|| (KwdInorgUncommon && akBaseItem.HasKeyword(KwdInorgUncommon)) \
		|| (KwdInorgRare && akBaseItem.HasKeyword(KwdInorgRare)) \
		|| (KwdSolid && akBaseItem.HasKeyword(KwdSolid)) \
		|| (KwdGas && akBaseItem.HasKeyword(KwdGas)) \
		|| (KwdLiquid && akBaseItem.HasKeyword(KwdLiquid)) \
		|| (KwdOrganic && akBaseItem.HasKeyword(KwdOrganic))
EndFunction

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer, int aiTransferReason)
	If !bRank2Active || GetStage() != 20 || iContractType != 3
		Return
	EndIf
	If akSourceContainer == None && aiTransferReason == 0 && aiItemCount > 0 && IsExtractableResourceForm(akBaseItem)
		iContractProg += aiItemCount
		If iContractProg > 12
			iContractProg = 12
		EndIf
		Debug.Notification("XP Assignment 3/3 (Extraction): " + iContractProg + " / 12")
		If iContractProg >= 12
			CompleteRotatingContract()
		EndIf
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, ObjectReference akVictim)
	If !bRank2Active || GetStage() != 20 || iContractType != 3
		Return
	EndIf
	iContractProg += 4
	If iContractProg > 12
		iContractProg = 12
	EndIf
	Debug.Notification("XP Assignment 3/3 (Combat): " + iContractProg + " / 12")
	If iContractProg >= 12
		CompleteRotatingContract()
	EndIf
EndEvent

Bool Function OrderHabitatKitByRadio()
	ResolveRuntimeForms()
	SyncAndraphonOutpostAlias()
	ElSecretoDeVasco_Act3Controller act3 = GetAct3Controller()
	Actor p = Game.GetPlayer()
	If !act3 || !p
		Return False
	EndIf
	ObjectReference andRef = Alias_AndraphonOutpost.GetRef()

	; Kit basico 5 estructuras distintas: 25 Al, 17 Pb, 15 Sealant, 4 Fe
	Int defAl = 25 - act3.GetTotalCount(ResAluminum, andRef)
	If defAl < 0
		defAl = 0
	EndIf
	Int defPb = 17 - act3.GetTotalCount(ResLead, andRef)
	If defPb < 0
		defPb = 0
	EndIf
	Int defSeal = 15 - act3.GetTotalCount(ResSealant, andRef)
	If defSeal < 0
		defSeal = 0
	EndIf
	Int defFe = 4 - act3.GetTotalCount(ResIron, andRef)
	If defFe < 0
		defFe = 0
	EndIf

	Int totalUnits = defAl + defPb + defSeal + defFe
	If totalUnits <= 0
		Message mHave = GetRank2Message(0x00000F85)
		If mHave
			mHave.Show()
		EndIf
		Return False
	EndIf

	Int rawCost = (defAl * 7) + (defPb * 7) + (defSeal * 12) + (defFe * 7)
	Int totalCost = Math.Ceiling(rawCost * 1.20)
	If totalCost < totalUnits
		totalCost = totalUnits
	EndIf
	Int playerCreds = p.GetItemCount(ItemCredits)

	Message mConf = GetRank2Message(0x00000F84)
	If !mConf || mConf.Show(totalUnits as Float, totalCost as Float, playerCreds as Float) != 0
		Return False
	EndIf

	If playerCreds < totalCost
		Message mNoCreds = act3.GetAct3Message(0x00000F73)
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
	If defAl > 0 && ResAluminum
		destRef.AddItem(ResAluminum, defAl, True)
	EndIf
	If defPb > 0 && ResLead
		destRef.AddItem(ResLead, defPb, True)
	EndIf
	If defSeal > 0 && ResSealant
		destRef.AddItem(ResSealant, defSeal, True)
	EndIf
	If defFe > 0 && ResIron
		destRef.AddItem(ResIron, defFe, True)
	EndIf

	Message mOk = act3.GetAct3Message(0x00000F72)
	If mOk
		mOk.Show(totalCost as Float, totalUnits as Float)
	EndIf
	Return True
EndFunction

Function ReplayRank2StepVoice()
	If bReplayBusy
		Return
	EndIf
	bReplayBusy = True
	Int st = GetStage()
	If st == 10
		If bBriefedOnAndraphon || IsPlayerAtAndraphonOutpost()
			SpeakVascoLine(0x00000F27)
		Else
			SpeakVascoLine(0x00000F23)
		EndIf
	ElseIf st == 20
		If iContractsCompleted == 0 && iContractProg == 0
			SpeakVascoLine(0x00000F24)
		Else
			SpeakVascoLine(0x00000F25)
		EndIf
	Else
		SpeakVascoLine(0x00000F26)
	EndIf
	bReplayBusy = False
EndFunction

Function OpenRank2TransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	bMenuBusy = True
	bCloseMenuNow = False
	ResolveRuntimeForms()
	Message mMenu = GetRank2Message(0x00000F81)
	If !mMenu
		bMenuBusy = False
		Return
	EndIf

	Bool bLoop = True
	While bLoop
		Int btn = mMenu.Show()
		If btn == 0
			Message mStat = GetRank2Message(0x00000F82)
			Int phase = 1
			If GetStage() >= 20
				phase = 2
			EndIf
			Int structCount = 0
			If PlacedStructureBases
				structCount = PlacedStructureBases.Length
			EndIf
			Actor p = Game.GetPlayer()
			Int pLvl = 1
			If p
				pLvl = p.GetLevel()
			EndIf
			If mStat && mStat.Show(phase as Float, structCount as Float, iContractType as Float, iContractProg as Float, GetCurrentContractTarget() as Float, pLvl as Float, iContractsCompleted as Float) == 0
				bLoop = False
			EndIf
		ElseIf btn == 1
			OrderHabitatKitByRadio()
		ElseIf btn == 2
			bLoop = False
			bMenuBusy = False
			ElSecretoDeVasco_Act3Controller act3Shop = GetAct3Controller()
			If act3Shop
				act3Shop.OpenRadioBarterStore()
			EndIf
			Return
		ElseIf btn == 3
			Message mGuide = GetRank2Message(0x00000F83)
			If mGuide && mGuide.Show() == 0
				bLoop = False
			EndIf
		ElseIf btn == 4
			bLoop = False
			bMenuBusy = False
			ReplayRank2StepVoice()
			Return
		ElseIf btn == 5
			If GetStage() == 10
				Message mSkip = GetRank2Message(0x00000F86)
				If mSkip && mSkip.Show() == 0
					SkipToPhase2FromMenu()
					bLoop = False
				EndIf
			Else
				Debug.Notification("You are already in Phase 2 (XP assignments and Rank 2).")
			EndIf
		ElseIf btn == 6
			ElSecretoDeVasco_Act3Controller act3Bring = GetAct3Controller()
			If act3Bring
				Actor v = GetVascoActor()
				If v
					v.StopCombat()
				EndIf
				act3Bring.BringVascoCloseToPlayer(4.0)
				act3Bring.SyncVascoFollowAlias()
				If act3Bring.MsgVascoCalled
					act3Bring.MsgVascoCalled.Show()
				EndIf
			EndIf
			bLoop = False
		Else
			bLoop = False
		EndIf
	EndWhile

	bMenuBusy = False
EndFunction
