Scriptname ElSecretoDeVasco_ShipController extends Quest
{Subrama naval previa al Acto III de El secreto de Vasco: Recogida de la Galileo III de Walter Stroud en Gagarin Landing + 3 prácticas guiadas de combate espacial en órbita.}

Quest Property Act1Quest Auto Mandatory
Quest Property Act3Quest Auto Mandatory
ReferenceAlias Property Alias_Vasco Auto Mandatory
ReferenceAlias Property Alias_GalileoShip Auto Mandatory
ReferenceAlias Property Alias_EnemyShip1 Auto Mandatory
ReferenceAlias Property Alias_EnemyShip2 Auto Mandatory
ReferenceAlias Property Alias_EnemyShip3 Auto Mandatory
Location Property LocGagarin Auto Mandatory
Location Property LocGagarinSurface Auto Mandatory
Location Property LocGagarinOrbit Auto Mandatory
Location Property LocGagarinLanding Auto Mandatory
MiscObject Property ItemCredits Auto Mandatory

Form FormGalileoShip = None
Form FormShipRepairKit = None
Form FormSpacerRaccoon01 = None
Form FormSpacerScarab01 = None
Form FormSpacerRaven01 = None
Quest SQPlayerShipQuest = None
ActorValue AVHealth = None
ActorValue AVShieldHealth = None
ActorValue AVShieldMaxHealthMult = None
ActorValue AVKineticDmgMult = None
ActorValue AVEnergyDmgMult = None
ActorValue AVParticleDmgMult = None
ActorValue AVMissileDmgMult = None
ActorValue AVTurretDmgMult = None
Perk PerkCrewShipShields = None
Location LocJemison = None
Location LocJemisonOrbit = None

SpaceshipReference LastRegisteredShip = None
Bool bMenuBusy = False
Bool bCloseTransceiverNow = False
Bool bClosePromptedDone = False
Bool bAdvancing = False
Bool bReplayBusy = False
Bool bSpeechBusy = False
Topic LastSpokenTopic = None
Float LastSpokenTime = 0.0
Bool bWaveActive = False
Bool bSpawningWave = False
Bool bOrbitWavePrompted = False
Bool bWarnedUCOrbit = False
Bool bEnemy1Dead = False
Bool bEnemy2Dead = False
Bool bEnemy3Dead = False
Bool bPromptedHandover = False
Bool bPromptedWave1 = False
Bool bShipBuffApplied = False
Bool bClearedOldUCDrillBounty = False

Int TimerPoll = 80
Int TimerCombatPoll = 81
Int TimerVascoVoiceEscort = 82

Event OnInit()
	RegisterEvents()
	If GetStage() >= 100 && !IsCompleted()
		CompleteQuest()
	EndIf
	SyncShipState()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	bMenuBusy = False
	bAdvancing = False
	bReplayBusy = False
	bSpeechBusy = False
	LastSpokenTopic = None
	LastSpokenTime = 0.0
	bSpawningWave = False
	bOrbitWavePrompted = False
	bWarnedUCOrbit = False
	Actor vSafe = GetVascoActor()
	If vSafe
		vSafe.SetRestrained(False)
		vSafe.ClearLookAt()
		vSafe.EvaluatePackage(True)
	EndIf
	RegisterEvents()
	If GetStage() >= 100 && !IsCompleted()
		CompleteQuest()
	EndIf
	SyncShipState()
	ClearAccidentalUCDrillBountyOnce()
EndEvent

Bool Function ClearSingleUCFactionHostility(Int aiFormId)
	Faction f = Game.GetFormFromFile(aiFormId, "Starfield.esm") as Faction
	If !f
		Return False
	EndIf
	Bool changed = False
	If f.GetCrimeGold() > 0 || f.GetCrimeGoldViolent() > 0
		f.SetCrimeGold(0)
		f.SetCrimeGoldViolent(0)
		changed = True
	EndIf
	If f.IsPlayerEnemy()
		f.SetPlayerEnemy(False)
		changed = True
	EndIf
	Return changed
EndFunction

Function ClearAccidentalUCDrillBountyOnce()
	If bClearedOldUCDrillBounty || GetStage() < 40
		Return
	EndIf
	bClearedOldUCDrillBounty = True
	Bool clearedAny = False
	If ClearSingleUCFactionHostility(0x0005BD93)
		clearedAny = True
	EndIf
	If ClearSingleUCFactionHostility(0x0030C088)
		clearedAny = True
	EndIf
	If ClearSingleUCFactionHostility(0x00052ADC)
		clearedAny = True
	EndIf
	If ClearSingleUCFactionHostility(0x0013788F)
		clearedAny = True
	EndIf
	If ClearSingleUCFactionHostility(0x002733AF)
		clearedAny = True
	EndIf
	If ClearSingleUCFactionHostility(0x00052ADB)
		clearedAny = True
	EndIf
	If clearedAny
		Actor p = Game.GetPlayer()
		If p
			p.StopCombatAlarm()
		EndIf
		SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
		If ship
			ship.StopCombatAlarm()
		EndIf
		Debug.Notification("Vasco: Incidente de prácticas en órbita anulado — recompensa y alerta de la CU eliminadas.")
	EndIf
EndFunction

Function ResolveRuntimeForms()
	If !FormGalileoShip
		FormGalileoShip = Game.GetFormFromFile(0x000423C2, "Starfield.esm")
	EndIf
	If !FormShipRepairKit
		FormShipRepairKit = Game.GetFormFromFile(0x0003FB19, "Starfield.esm")
	EndIf
	If !FormSpacerRaccoon01
		FormSpacerRaccoon01 = Game.GetFormFromFile(0x00322C13, "Starfield.esm")
	EndIf
	If !FormSpacerScarab01
		FormSpacerScarab01 = Game.GetFormFromFile(0x00322C17, "Starfield.esm")
	EndIf
	If !FormSpacerRaven01
		FormSpacerRaven01 = Game.GetFormFromFile(0x00322C15, "Starfield.esm")
	EndIf
	If !SQPlayerShipQuest
		SQPlayerShipQuest = Game.GetFormFromFile(0x000174A2, "Starfield.esm") as Quest
	EndIf
	If !AVHealth
		AVHealth = Game.GetFormFromFile(0x000002D4, "Starfield.esm") as ActorValue
	EndIf
	If !AVShieldHealth
		AVShieldHealth = Game.GetFormFromFile(0x0024A05F, "Starfield.esm") as ActorValue
	EndIf
	If !AVShieldMaxHealthMult
		AVShieldMaxHealthMult = Game.GetFormFromFile(0x000C1125, "Starfield.esm") as ActorValue
	EndIf
	If !AVKineticDmgMult
		AVKineticDmgMult = Game.GetFormFromFile(0x00022263, "Starfield.esm") as ActorValue
	EndIf
	If !AVEnergyDmgMult
		AVEnergyDmgMult = Game.GetFormFromFile(0x00022264, "Starfield.esm") as ActorValue
	EndIf
	If !AVParticleDmgMult
		AVParticleDmgMult = Game.GetFormFromFile(0x002C7F05, "Starfield.esm") as ActorValue
	EndIf
	If !AVMissileDmgMult
		AVMissileDmgMult = Game.GetFormFromFile(0x002C7F07, "Starfield.esm") as ActorValue
	EndIf
	If !AVTurretDmgMult
		AVTurretDmgMult = Game.GetFormFromFile(0x002C7F06, "Starfield.esm") as ActorValue
	EndIf
	If !PerkCrewShipShields
		PerkCrewShipShields = Game.GetFormFromFile(0x0001C06C, "Starfield.esm") as Perk
	EndIf
	If !LocJemison
		LocJemison = Game.GetFormFromFile(0x0001AB29, "Starfield.esm") as Location
	EndIf
	If !LocJemisonOrbit
		LocJemisonOrbit = Game.GetFormFromFile(0x0001AB2C, "Starfield.esm") as Location
	EndIf
EndFunction

Function RegisterEvents()
	Actor p = Game.GetPlayer()
	If p
		RegisterForRemoteEvent(p, "OnPlayerLoadGame")
		RegisterForRemoteEvent(p, "OnLocationChange")
		RegisterForRemoteEvent(p, "OnExitShipInterior")
		RegisterForRemoteEvent(p, "OnHomeShipSet")
	EndIf
	RegisterForRemoteEvent(Alias_EnemyShip1, "OnDeath")
	RegisterForRemoteEvent(Alias_EnemyShip2, "OnDeath")
	RegisterForRemoteEvent(Alias_EnemyShip3, "OnDeath")
	RegisterForRemoteEvent(Alias_EnemyShip1, "OnDying")
	RegisterForRemoteEvent(Alias_EnemyShip2, "OnDying")
	RegisterForRemoteEvent(Alias_EnemyShip3, "OnDying")
	RegisterShipEvents(Game.GetPlayerHomeSpaceShip())
EndFunction

Function RegisterShipEvents(SpaceshipReference akShip)
	If LastRegisteredShip && LastRegisteredShip != akShip
		UnregisterForRemoteEvent(LastRegisteredShip, "OnLocationChange")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipLanding")
		UnregisterForRemoteEvent(LastRegisteredShip, "OnShipTakeOff")
	EndIf
	LastRegisteredShip = akShip
	If akShip
		RegisterForRemoteEvent(akShip, "OnLocationChange")
		RegisterForRemoteEvent(akShip, "OnShipLanding")
		RegisterForRemoteEvent(akShip, "OnShipTakeOff")
	EndIf
EndFunction

Event Actor.OnHomeShipSet(Actor akSender, SpaceshipReference akShip, SpaceshipReference akPrevious)
	RegisterShipEvents(akShip)
EndEvent

Actor Function GetVascoActor()
	Return Alias_Vasco.GetActorReference()
EndFunction

Message Function GetShipMessage(Int aiLocalFormId)
	Return Game.GetFormFromFile(aiLocalFormId, "ElSecretoDeVasco.esm") as Message
EndFunction

Topic Function GetShipTopic(Int aiLocalFormId)
	Return Game.GetFormFromFile(aiLocalFormId, "ElSecretoDeVasco.esm") as Topic
EndFunction

Bool Function IsShipSubbranchActive()
	Int st = GetStage()
	Return st >= 10 && st < 100
EndFunction

Bool Function IsShipSubbranchDone()
	Return GetStage() >= 100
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
	Bool inSpace = IsPlayerInSpaceNow()
	If akSpeaker == GetVascoActor()
		If abInHead && p && !inSpace && !p.IsInInterior()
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
	If akSpeaker == GetVascoActor()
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

Function WaitForVascoSilence(Actor akVasco, Float afMaxSec)
	Actor p = Game.GetPlayer()
	Int maxTicks = (afMaxSec / 0.25) as Int
	Int ticks = 0
	Utility.Wait(0.5)
	While ((akVasco && akVasco.IsTalking()) || (p && p.IsTalking())) && ticks < maxTicks
		Utility.Wait(0.25)
		ticks += 1
	EndWhile
EndFunction

Function HideAllObjectives()
	SetObjectiveDisplayed(10, False)
	SetObjectiveDisplayed(20, False)
	SetObjectiveDisplayed(30, False)
	SetObjectiveDisplayed(40, False)
	SetObjectiveDisplayed(50, False)
	SetObjectiveDisplayed(60, False)
EndFunction

Function DisplayCurrentObjective(Int aiObj)
	HideAllObjectives()
	SetObjectiveDisplayed(aiObj, True, True)
	Self.SetActive(True)
EndFunction

Bool Function IsPlayerInSpaceNow()
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !p || !ship || ship.IsLanded()
		Return False
	EndIf
	Return ship.IsInSpace() || p.IsInSpace()
EndFunction

Bool Function IsPlayerLandedOnGagarin()
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !p || !ship || IsPlayerInSpaceNow() || !ship.IsLanded()
		Return False
	EndIf
	Return p.IsInLocation(LocGagarinLanding) \
		|| p.IsInLocation(LocGagarinSurface) \
		|| p.IsInLocation(LocGagarin) \
		|| ship.IsInLocation(LocGagarinLanding) \
		|| ship.IsInLocation(LocGagarinSurface) \
		|| ship.IsInLocation(LocGagarin)
EndFunction

Bool Function IsPlayerInGagarinOrbit()
	If !IsPlayerInSpaceNow()
		Return False
	EndIf
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	Return p.IsInLocation(LocGagarinOrbit) \
		|| p.IsInLocation(LocGagarin) \
		|| ship.IsInLocation(LocGagarinOrbit) \
		|| ship.IsInLocation(LocGagarin)
EndFunction

Bool Function IsInUCPatrolledOrbit()
	If !IsPlayerInSpaceNow()
		Return False
	EndIf
	ResolveRuntimeForms()
	Actor p = Game.GetPlayer()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If p.IsInLocation(LocGagarinOrbit) || p.IsInLocation(LocGagarin) || ship.IsInLocation(LocGagarinOrbit) || ship.IsInLocation(LocGagarin)
		Return True
	EndIf
	If (LocJemisonOrbit && (p.IsInLocation(LocJemisonOrbit) || ship.IsInLocation(LocJemisonOrbit))) \
		|| (LocJemison && (p.IsInLocation(LocJemison) || ship.IsInLocation(LocJemison)))
		Return True
	EndIf
	Return False
EndFunction

Bool Function IsPlayerInSafeTrainingOrbit()
	Return IsPlayerInSpaceNow() && !IsInUCPatrolledOrbit()
EndFunction

Function StartShipSubbranch()
	ResolveRuntimeForms()
	RegisterEvents()
	If GetStage() >= 100
		Return
	EndIf
	bPromptedHandover = False
	bPromptedWave1 = False
	bWaveActive = False
	bSpawningWave = False
	bOrbitWavePrompted = False
	bWarnedUCOrbit = False
	bEnemy1Dead = False
	bEnemy2Dead = False
	bEnemy3Dead = False
	bShipBuffApplied = False

	SetStage(10)
	DisplayCurrentObjective(10)
	StartTimer(2.0, TimerPoll)

	Actor vasco = GetVascoActor()
	SpeakLine(vasco, GetShipTopic(0x00000F30), True)
	CheckProgress()
EndFunction

Function SyncShipState()
	ResolveRuntimeForms()
	RegisterEvents()
	Int st = GetStage()
	If st < 10 || st >= 100
		CancelTimer(TimerPoll)
		CancelTimer(TimerCombatPoll)
		Return
	EndIf
	If st == 10 || st == 20 || st == 30 || st == 40 || st == 50 || st == 60
		DisplayCurrentObjective(st)
	EndIf
	StartTimer(2.0, TimerPoll)
	If bWaveActive
		StartTimer(1.5, TimerCombatPoll)
	EndIf
	CheckProgress()
EndFunction

Function CheckProgress()
	If bAdvancing || bMenuBusy
		Return
	EndIf
	Int st = GetStage()
	If st < 10 || st >= 100
		Return
	EndIf
	Actor p = Game.GetPlayer()
	If !p
		Return
	EndIf

	If st == 10
		If IsPlayerLandedOnGagarin() && !p.IsInInterior()
			bAdvancing = True
			SetObjectiveCompleted(10, True)
			SetStage(20)
			DisplayCurrentObjective(20)
			Actor vasco = GetVascoActor()
			SpeakLine(vasco, GetShipTopic(0x00000F31), True)
			WaitForVascoSilence(vasco, 20.0)
			bAdvancing = False
			If !bPromptedHandover && !Utility.IsGameMenuPaused() && IsPlayerLandedOnGagarin() && !p.IsInInterior()
				bPromptedHandover = True
				PromptHandoverDialog()
			EndIf
		EndIf
	ElseIf st == 20
		If !bPromptedHandover && IsPlayerLandedOnGagarin() && !p.IsInInterior() && !Utility.IsGameMenuPaused()
			bPromptedHandover = True
			PromptHandoverDialog()
		EndIf
	ElseIf st == 30
		If !IsPlayerInSpaceNow()
			bPromptedWave1 = False
			bWarnedUCOrbit = False
		ElseIf IsInUCPatrolledOrbit()
			bPromptedWave1 = False
			If !bWarnedUCOrbit && !bSpawningWave && !Utility.IsGameMenuPaused()
				bWarnedUCOrbit = True
				bMenuBusy = True
				Message mLeave = GetShipMessage(0x00000F19)
				If mLeave
					mLeave.Show()
				EndIf
				bMenuBusy = False
			EndIf
		ElseIf IsPlayerInSafeTrainingOrbit()
			bWarnedUCOrbit = False
			If !bPromptedWave1 && !bSpawningWave && !Utility.IsGameMenuPaused()
				bPromptedWave1 = True
				PromptWaveStart(1)
			EndIf
		EndIf
	ElseIf st == 40 || st == 50 || st == 60
		If !IsPlayerInSpaceNow()
			If bWaveActive
				CleanupActiveEnemies(False)
				bWaveActive = False
				CancelTimer(TimerCombatPoll)
			EndIf
			bOrbitWavePrompted = False
			bWarnedUCOrbit = False
		ElseIf IsInUCPatrolledOrbit()
			If bWaveActive
				CleanupActiveEnemies(True)
				bWaveActive = False
				CancelTimer(TimerCombatPoll)
			EndIf
			bOrbitWavePrompted = False
			If !bWarnedUCOrbit && !bSpawningWave && !Utility.IsGameMenuPaused()
				bWarnedUCOrbit = True
				bMenuBusy = True
				Message mLeave2 = GetShipMessage(0x00000F19)
				If mLeave2
					mLeave2.Show()
				EndIf
				bMenuBusy = False
			EndIf
		ElseIf IsPlayerInSafeTrainingOrbit()
			bWarnedUCOrbit = False
			If bWaveActive
				CheckWaveCleared()
			ElseIf !bSpawningWave && !bOrbitWavePrompted && !Utility.IsGameMenuPaused()
				Int pendingWave = 1
				If st == 50
					pendingWave = 2
				ElseIf st == 60
					pendingWave = 3
				EndIf
				bOrbitWavePrompted = True
				PromptWaveStart(pendingWave)
			EndIf
		EndIf
	EndIf
EndFunction

Function PromptHandoverDialog()
	If bMenuBusy || GetStage() != 20
		Return
	EndIf
	bMenuBusy = True
	Message mPrompt = GetShipMessage(0x00000F11)
	If mPrompt
		Int btn = mPrompt.Show()
		If btn == 0
			bMenuBusy = False
			ClaimGalileoShip()
			Return
		EndIf
	EndIf
	bMenuBusy = False
EndFunction

Bool Function ClaimGalileoShip()
	If GetStage() < 10 || GetStage() >= 30
		Return False
	EndIf
	ResolveRuntimeForms()
	Actor p = Game.GetPlayer()
	If !p || IsPlayerInSpaceNow() || p.IsInInterior() || !IsPlayerLandedOnGagarin()
		Message mExt = GetShipMessage(0x00000F16)
		If mExt
			mExt.Show()
		EndIf
		Return False
	EndIf
	SQ_PlayerShipScript sqShip = SQPlayerShipQuest as SQ_PlayerShipScript
	If !sqShip || !FormGalileoShip
		Return False
	EndIf

	SpaceshipReference oldShip = Game.GetPlayerHomeSpaceShip()
	ObjectReference padMarker = None
	If oldShip && sqShip.LandingMarkerKeyword
		padMarker = oldShip.GetLinkedRef(sqShip.LandingMarkerKeyword)
	EndIf
	If !padMarker && sqShip.PlayerShipLandingMarker
		padMarker = sqShip.PlayerShipLandingMarker.GetRef()
	EndIf
	If !padMarker && oldShip && sqShip.CurrentInteractionLinkedRefKeyword
		padMarker = oldShip.GetLinkedRef(sqShip.CurrentInteractionLinkedRefKeyword)
	EndIf
	If !padMarker
		padMarker = oldShip
	EndIf
	If !padMarker
		Message mExt2 = GetShipMessage(0x00000F16)
		If mExt2
			mExt2.Show()
		EndIf
		Return False
	EndIf

	bAdvancing = True
	If oldShip && oldShip != padMarker
		oldShip.Disable()
	EndIf

	SpaceshipReference galileo = padMarker.PlaceShipAtMe(FormGalileoShip, 4, False, True, True, False)
	If !galileo
		If oldShip && oldShip != padMarker
			oldShip.Enable()
		EndIf
		bAdvancing = False
		Return False
	EndIf

	sqShip.AddPlayerOwnedShip(galileo)
	sqShip.ResetHomeShip(galileo)
	If sqShip.CurrentInteractionLinkedRefKeyword
		galileo.SetLinkedRef(padMarker, sqShip.CurrentInteractionLinkedRefKeyword)
	EndIf
	If sqShip.LandingMarkerKeyword
		galileo.SetLinkedRef(padMarker, sqShip.LandingMarkerKeyword)
	EndIf
	galileo.Enable()
	sqShip.ResetPlayerShip(galileo)

	ApplyGalileoTacticalBuffs(galileo)
	Alias_GalileoShip.ForceRefTo(galileo)
	RegisterShipEvents(galileo)

	ElSecretoDeVasco_QuestController mainCtrl = Act1Quest as ElSecretoDeVasco_QuestController
	If mainCtrl
		mainCtrl.SyncAllVascoIsolation()
	EndIf

	If GetStage() < 20
		SetObjectiveCompleted(10, True)
	EndIf
	SetObjectiveCompleted(20, True)
	SetStage(30)
	DisplayCurrentObjective(30)
	bPromptedWave1 = False
	bAdvancing = False

	Message mDeliv = GetShipMessage(0x00000F12)
	If mDeliv
		mDeliv.Show()
	EndIf
	SpeakLine(GetVascoActor(), GetShipTopic(0x00000F32), True)
	Return True
EndFunction

Function ApplyGalileoTacticalBuffs(SpaceshipReference akShip)
	If !akShip || bShipBuffApplied
		Return
	EndIf
	bShipBuffApplied = True
	ResolveRuntimeForms()
	If PerkCrewShipShields && !akShip.HasPerk(PerkCrewShipShields)
		akShip.AddPerk(PerkCrewShipShields)
	EndIf
	If AVShieldMaxHealthMult
		akShip.ModValue(AVShieldMaxHealthMult, 0.50)
	EndIf
	If AVKineticDmgMult
		akShip.ModValue(AVKineticDmgMult, 0.35)
	EndIf
	If AVEnergyDmgMult
		akShip.ModValue(AVEnergyDmgMult, 0.35)
	EndIf
	If AVParticleDmgMult
		akShip.ModValue(AVParticleDmgMult, 0.35)
	EndIf
	If AVMissileDmgMult
		akShip.ModValue(AVMissileDmgMult, 0.35)
	EndIf
	If AVTurretDmgMult
		akShip.ModValue(AVTurretDmgMult, 0.35)
	EndIf
	If AVHealth
		akShip.RestoreValue(AVHealth, 99999.0)
	EndIf
	If AVShieldHealth
		akShip.RestoreValue(AVShieldHealth, 99999.0)
	EndIf
	If FormShipRepairKit
		akShip.AddItem(FormShipRepairKit, 10, False)
	EndIf
EndFunction

Function RestorePlayerShipStatus()
	ResolveRuntimeForms()
	SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
	If !ship
		Return
	EndIf
	If AVHealth
		ship.RestoreValue(AVHealth, 99999.0)
	EndIf
	If AVShieldHealth
		ship.RestoreValue(AVShieldHealth, 99999.0)
	EndIf
EndFunction

Function PromptWaveStart(Int aiWave)
	If bMenuBusy
		Return
	EndIf
	bMenuBusy = True
	Message mWave = GetShipMessage(0x00000F14)
	Message mGuide = GetShipMessage(0x00000F13)
	Int targetStage = 40
	If aiWave == 2
		targetStage = 50
	ElseIf aiWave >= 3
		targetStage = 60
	EndIf

	Bool bLoop = True
	While bLoop && mWave
		Int btn = mWave.Show(aiWave as Float, aiWave as Float)
		If btn == 0
			bLoop = False
			bMenuBusy = False
			If GetStage() < targetStage
				SetStage(targetStage)
			EndIf
			DisplayCurrentObjective(targetStage)
			SpawnTrainingWave(aiWave)
			Return
		ElseIf btn == 1 && mGuide
			If mGuide.Show() == 0
				bLoop = False
			EndIf
		Else
			bLoop = False
			If GetStage() < targetStage
				SetStage(targetStage)
			EndIf
			DisplayCurrentObjective(targetStage)
		EndIf
	EndWhile
	bMenuBusy = False
EndFunction

Function CleanupSingleEnemyAlias(ReferenceAlias akAlias, Bool abInSpace)
	If !akAlias
		Return
	EndIf
	SpaceshipReference s = akAlias.GetRef() as SpaceshipReference
	If s
		If !s.IsDead() && !s.IsDisabled() && !s.IsDeleted()
			If abInSpace
				s.DisableWithGravJumpNoWait()
			Else
				s.DisableNoWait()
			EndIf
		EndIf
		akAlias.Clear()
	EndIf
EndFunction

Function CleanupActiveEnemies(Bool abInSpace = True)
	CleanupSingleEnemyAlias(Alias_EnemyShip1, abInSpace)
	CleanupSingleEnemyAlias(Alias_EnemyShip2, abInSpace)
	CleanupSingleEnemyAlias(Alias_EnemyShip3, abInSpace)
EndFunction

SpaceshipReference Function SpawnSingleEnemy(SpaceshipReference akPlayerShip, Form akBase, Int aiLevelMod, Float afXOff, Float afYOff, ReferenceAlias akAlias, Float afZOff = 0.0)
	If !akPlayerShip || !akBase || !akAlias
		Return None
	EndIf
	SpaceshipReference enemy = akPlayerShip.PlaceShipAtMeOffset(akBase, afXOff, afYOff, afZOff, aiLevelMod, False, True, True, True, akAlias)
	If enemy
		akAlias.ForceRefTo(enemy)
		enemy.EnableWithGravJumpNoWait()
	EndIf
	Return enemy
EndFunction

Function WaitForShipEnabled(SpaceshipReference akShip)
	If !akShip
		Return
	EndIf
	Int tries = 0
	While akShip.IsDisabled() && !akShip.IsDead() && !akShip.IsDeleted() && tries < 25
		Utility.Wait(0.2)
		tries += 1
	EndWhile
EndFunction

Function EngageEnemyShip(SpaceshipReference akEnemy, SpaceshipReference akPlayerShip)
	If !akEnemy || !akPlayerShip || akEnemy.IsDead() || akEnemy.IsDisabled()
		Return
	EndIf
	akEnemy.SetCrimeFaction(None)
	akEnemy.StartCombat(akPlayerShip, True)
EndFunction

Function SpawnTrainingWave(Int aiWave)
	If bSpawningWave
		Return
	EndIf
	ResolveRuntimeForms()
	Actor p = Game.GetPlayer()
	SpaceshipReference playerShip = Game.GetPlayerHomeSpaceShip()
	If !p || !playerShip || !IsPlayerInSpaceNow()
		Return
	EndIf
	If IsInUCPatrolledOrbit()
		bMenuBusy = True
		Message mLeave = GetShipMessage(0x00000F19)
		If mLeave
			mLeave.Show()
		EndIf
		bMenuBusy = False
		Return
	EndIf
	If !IsPlayerInSafeTrainingOrbit()
		Return
	EndIf

	bSpawningWave = True
	bOrbitWavePrompted = True
	bEnemy1Dead = False
	bEnemy2Dead = False
	bEnemy3Dead = False

	Int targetStage = 40
	If aiWave == 2
		targetStage = 50
	ElseIf aiWave >= 3
		targetStage = 60
	EndIf
	If GetStage() < targetStage
		SetStage(targetStage)
	EndIf

	CleanupActiveEnemies(True)
	RestorePlayerShipStatus()

	Actor vasco = GetVascoActor()
	If aiWave == 1
		SpeakLine(vasco, GetShipTopic(0x00000F33), True)
	ElseIf aiWave == 2
		SpeakLine(vasco, GetShipTopic(0x00000F34), True)
	Else
		SpeakLine(vasco, GetShipTopic(0x00000F35), True)
	EndIf
	Utility.Wait(2.0)

	playerShip = Game.GetPlayerHomeSpaceShip()
	If !playerShip || !IsPlayerInSafeTrainingOrbit()
		bSpawningWave = False
		Return
	EndIf

	SpaceshipReference e1 = SpawnSingleEnemy(playerShip, FormSpacerRaccoon01, 0, 0.0, 950.0, Alias_EnemyShip1, 0.0)
	SpaceshipReference e2 = None
	SpaceshipReference e3 = None
	If aiWave >= 2
		e2 = SpawnSingleEnemy(playerShip, FormSpacerScarab01, 1, -360.0, 1100.0, Alias_EnemyShip2, 60.0)
	EndIf
	If aiWave >= 3
		e3 = SpawnSingleEnemy(playerShip, FormSpacerRaven01, 1, 360.0, 1100.0, Alias_EnemyShip3, -60.0)
	EndIf

	WaitForShipEnabled(e1)
	WaitForShipEnabled(e2)
	WaitForShipEnabled(e3)

	If !IsPlayerInSafeTrainingOrbit()
		CleanupActiveEnemies(True)
		bSpawningWave = False
		Return
	EndIf

	If !e1
		bEnemy1Dead = True
	EndIf
	If !e2
		bEnemy2Dead = True
	EndIf
	If !e3
		bEnemy3Dead = True
	EndIf

	DisplayCurrentObjective(targetStage)
	EngageEnemyShip(e1, playerShip)
	EngageEnemyShip(e2, playerShip)
	EngageEnemyShip(e3, playerShip)

	bWaveActive = True
	bSpawningWave = False
	StartTimer(1.5, TimerCombatPoll)
EndFunction

Bool Function IsEnemyAlive(ReferenceAlias akAlias, Bool abMarkedDead)
	If abMarkedDead || !akAlias
		Return False
	EndIf
	SpaceshipReference s = akAlias.GetRef() as SpaceshipReference
	If !s || s.IsDead() || s.IsDisabled() || s.IsDeleted()
		Return False
	EndIf
	If AVHealth && s.GetValue(AVHealth) <= 0.0
		Return False
	EndIf
	Return True
EndFunction

Function MarkEnemyAliasDead(ReferenceAlias akSource)
	If akSource == Alias_EnemyShip1
		bEnemy1Dead = True
	ElseIf akSource == Alias_EnemyShip2
		bEnemy2Dead = True
	ElseIf akSource == Alias_EnemyShip3
		bEnemy3Dead = True
	EndIf
EndFunction

Function CheckWaveCleared()
	If !bWaveActive || bAdvancing || bSpawningWave
		Return
	EndIf
	Int alive = 0
	If IsEnemyAlive(Alias_EnemyShip1, bEnemy1Dead)
		alive += 1
	EndIf
	If IsEnemyAlive(Alias_EnemyShip2, bEnemy2Dead)
		alive += 1
	EndIf
	If IsEnemyAlive(Alias_EnemyShip3, bEnemy3Dead)
		alive += 1
	EndIf
	If alive > 0
		Return
	EndIf

	bWaveActive = False
	CancelTimer(TimerCombatPoll)
	Alias_EnemyShip1.Clear()
	Alias_EnemyShip2.Clear()
	Alias_EnemyShip3.Clear()
	bEnemy1Dead = False
	bEnemy2Dead = False
	bEnemy3Dead = False

	Int st = GetStage()
	If st == 40
		bAdvancing = True
		SetObjectiveCompleted(40, True)
		SetStage(50)
		DisplayCurrentObjective(50)
		bOrbitWavePrompted = False
		Utility.Wait(2.5)
		bAdvancing = False
		If !Utility.IsGameMenuPaused() && IsPlayerInSafeTrainingOrbit()
			bOrbitWavePrompted = True
			PromptWaveStart(2)
		EndIf
	ElseIf st == 50
		bAdvancing = True
		SetObjectiveCompleted(50, True)
		SetStage(60)
		DisplayCurrentObjective(60)
		bOrbitWavePrompted = False
		Utility.Wait(2.5)
		bAdvancing = False
		If !Utility.IsGameMenuPaused() && IsPlayerInSafeTrainingOrbit()
			bOrbitWavePrompted = True
			PromptWaveStart(3)
		EndIf
	ElseIf st == 60
		CompleteShipSubbranch(False)
	EndIf
EndFunction

Function CompleteShipSubbranch(Bool abSkippedDrills = False)
	If GetStage() >= 100
		Return
	EndIf
	bAdvancing = True
	bWaveActive = False
	CancelTimer(TimerPoll)
	CancelTimer(TimerCombatPoll)
	CleanupActiveEnemies(True)

	ResolveRuntimeForms()
	RestorePlayerShipStatus()
	If !abSkippedDrills
		SpaceshipReference ship = Game.GetPlayerHomeSpaceShip()
		If ship && FormShipRepairKit
			ship.AddItem(FormShipRepairKit, 5, False)
		EndIf
		Actor p = Game.GetPlayer()
		If p && ItemCredits
			p.AddItem(ItemCredits, 3000, False)
		EndIf
		Game.RewardPlayerXP(500, True)
	EndIf

	Int s = GetStage()
	If s >= 10 && s < 100
		SetObjectiveCompleted(s, True)
	EndIf
	HideAllObjectives()
	SetStage(100)
	Self.SetActive(False)
	CompleteQuest()

	SpeakLine(GetVascoActor(), GetShipTopic(0x00000F36), True)
	If !abSkippedDrills
		Message mDone = GetShipMessage(0x00000F17)
		If mDone
			mDone.Show()
		EndIf
	EndIf

	bAdvancing = False
	ElSecretoDeVasco_Act3Controller act3 = Act3Quest as ElSecretoDeVasco_Act3Controller
	If act3
		act3.OnShipSubbranchCompleted()
	EndIf
EndFunction

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
	CheckProgress()
EndEvent

Event Actor.OnExitShipInterior(Actor akSender, ObjectReference akShip)
	CheckProgress()
EndEvent

Event SpaceshipReference.OnLocationChange(SpaceshipReference akSender, Location akOldLoc, Location akNewLoc)
	CheckProgress()
EndEvent

Event SpaceshipReference.OnShipLanding(SpaceshipReference akSender, bool abComplete)
	If abComplete
		CheckProgress()
	EndIf
EndEvent

Event SpaceshipReference.OnShipTakeOff(SpaceshipReference akSender, bool abComplete)
	If abComplete
		Utility.Wait(1.0)
		CheckProgress()
	EndIf
EndEvent

Event ReferenceAlias.OnDeath(ReferenceAlias akSource, ObjectReference akKiller)
	MarkEnemyAliasDead(akSource)
	CheckWaveCleared()
EndEvent

Event ReferenceAlias.OnDying(ReferenceAlias akSource, ObjectReference akKiller)
	MarkEnemyAliasDead(akSource)
	CheckWaveCleared()
EndEvent

Event OnTimer(Int aiTimerID)
	Int st = GetStage()
	If aiTimerID == TimerPoll && st >= 10 && st < 100
		CheckProgress()
		If GetStage() >= 10 && GetStage() < 100
			StartTimer(2.0, TimerPoll)
		EndIf
	ElseIf aiTimerID == TimerCombatPoll && bWaveActive
		CheckWaveCleared()
		If bWaveActive
			StartTimer(1.5, TimerCombatPoll)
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
			If vEsc.IsInCombat() || IsPlayerInSpaceNow() || pEsc.IsInInterior()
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

Function ReplayShipStepVoice()
	If bReplayBusy
		Return
	EndIf
	bReplayBusy = True
	Int st = GetStage()
	Topic t = None
	If st <= 10
		t = GetShipTopic(0x00000F30)
	ElseIf st == 20
		t = GetShipTopic(0x00000F31)
	ElseIf st == 30
		t = GetShipTopic(0x00000F32)
	ElseIf st == 40
		t = GetShipTopic(0x00000F33)
	ElseIf st == 50
		t = GetShipTopic(0x00000F34)
	ElseIf st == 60
		t = GetShipTopic(0x00000F35)
	Else
		t = GetShipTopic(0x00000F36)
	EndIf
	SpeakLine(GetVascoActor(), t, True)
	bReplayBusy = False
EndFunction

Function ShowCurrentStepGuide()
	Int st = GetStage()
	If st <= 30
		Message mStep = GetShipMessage(0x00000F15)
		If mStep && mStep.Show() == 0
			bCloseTransceiverNow = True
		EndIf
	Else
		Message mGuide = GetShipMessage(0x00000F13)
		If mGuide && mGuide.Show() == 0
			bCloseTransceiverNow = True
		EndIf
	EndIf
EndFunction

Function OpenShipTransceiverMenu()
	If bMenuBusy
		Return
	EndIf
	bMenuBusy = True
	bCloseTransceiverNow = False
	Message menuMsg = GetShipMessage(0x00000F10)
	Message mGuide = GetShipMessage(0x00000F13)
	Message mMustClaim = GetShipMessage(0x00000F18)
	If !menuMsg
		bMenuBusy = False
		Return
	EndIf

	Bool bLoop = True
	While bLoop
		Int btn = menuMsg.Show()
		If btn == 0
			ShowCurrentStepGuide()
			If bCloseTransceiverNow
				bLoop = False
			EndIf
		ElseIf btn == 1
			bLoop = False
			bMenuBusy = False
			ReplayShipStepVoice()
			Return
		ElseIf btn == 2
			Int st = GetStage()
			bLoop = False
			bMenuBusy = False
			If st <= 20
				ClaimGalileoShip()
			ElseIf !IsPlayerInSpaceNow()
				Message mStepOrbit = GetShipMessage(0x00000F15)
				If mStepOrbit
					mStepOrbit.Show()
				Else
					Debug.Notification("Viaja a la órbita de Olivas (Alfa Centauri) para iniciar la práctica de combate.")
				EndIf
			ElseIf IsInUCPatrolledOrbit()
				Message mLeaveMenu = GetShipMessage(0x00000F19)
				If mLeaveMenu
					mLeaveMenu.Show()
				EndIf
			ElseIf st == 30 || st == 40
				If GetStage() < 40
					SetStage(40)
				EndIf
				DisplayCurrentObjective(40)
				SpawnTrainingWave(1)
			ElseIf st == 50
				SpawnTrainingWave(2)
			ElseIf st == 60
				SpawnTrainingWave(3)
			EndIf
			Return
		ElseIf btn == 3 && mGuide
			If mGuide.Show() == 0
				bLoop = False
			EndIf
		ElseIf btn == 4
			If GetStage() < 30
				If mMustClaim
					mMustClaim.Show()
				EndIf
			Else
				bLoop = False
				bMenuBusy = False
				CompleteShipSubbranch(True)
				Return
			EndIf
		Else
			bLoop = False
		EndIf
	EndWhile

	bMenuBusy = False
EndFunction
