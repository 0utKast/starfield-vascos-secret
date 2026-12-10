Scriptname ElSecretoDeVasco_VascoAlias extends ReferenceAlias
{Alias no destructivo sobre Vasco (000057BB): gestiona ofertas, menús exclusivos de misión y aislamiento de diálogos.}

Event OnLoad()
	ElSecretoDeVasco_QuestController ctrl = GetOwningQuest() as ElSecretoDeVasco_QuestController
	If ctrl
		ctrl.SyncAllVascoIsolation()
	EndIf
EndEvent

Event OnCellAttach()
	ElSecretoDeVasco_QuestController ctrl = GetOwningQuest() as ElSecretoDeVasco_QuestController
	If ctrl
		ctrl.SyncAllVascoIsolation()
	EndIf
EndEvent

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Game.GetPlayer()
		ElSecretoDeVasco_QuestController ctrl = GetOwningQuest() as ElSecretoDeVasco_QuestController
		If ctrl
			Int st = ctrl.GetStage()
			If st == 10
				ctrl.HandleVascoInteract()
			ElseIf st == 70 && ctrl.ShouldHandleLodgeWorkshopInteract()
				ctrl.HandleVascoWorkshopInteract()
			ElseIf st >= 20 && st < 100
				ctrl.HandleVascoActiveMissionInteract()
			ElseIf st >= 100
				ElSecretoDeVasco_Act2Controller act2 = ctrl.GetAct2Controller()
				If act2 && act2.GetStage() < 20
					act2.HandleVascoPostAct1Interact()
				ElseIf act2 && act2.GetStage() >= 20 && act2.GetStage() < 120
					ctrl.HandleVascoActiveMissionInteract()
				ElseIf act2 && act2.GetStage() >= 120
					ElSecretoDeVasco_Act3Controller act3 = ctrl.GetAct3Controller()
					If act3 && act3.GetStage() < 20
						act3.HandleVascoPostAct2Interact()
					ElseIf act3 && act3.GetStage() >= 20 && act3.GetStage() < 120
						ctrl.HandleVascoActiveMissionInteract()
					EndIf
				EndIf
			EndIf
		EndIf
	EndIf
EndEvent
