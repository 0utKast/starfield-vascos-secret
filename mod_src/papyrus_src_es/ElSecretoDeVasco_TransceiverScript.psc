Scriptname ElSecretoDeVasco_TransceiverScript extends ActiveMagicEffect
{Transceptor de Constelacion (0 kg): re-anade el objeto en silencio y abre el menu rapido de El secreto de Vasco.}

Quest Property ControllerQuest Auto Mandatory
Form Property TransceiverItem Auto Mandatory

Event OnEffectStart(ObjectReference akTarget, Actor akCaster, MagicEffect akBaseEffect, float afMagnitude, float afDuration)
	Actor p = Game.GetPlayer()
	If akTarget == p
		p.AddItem(TransceiverItem, 1, True)
		ElSecretoDeVasco_QuestController ctrl = ControllerQuest as ElSecretoDeVasco_QuestController
		If ctrl
			ctrl.OpenTransceiverMenu()
		EndIf
	EndIf
EndEvent
