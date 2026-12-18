-- MI20 cars: the game's own train transformator plus the bellows and the front lights (mi20_afficheur.script.lua)
function data()
return {
	updateScript = { fileName = "mi20_afficheur.script@mi20.updateFn", params = {} },
	updateParticleSystemScript = { fileName = "mi20_afficheur.script@mi20.updateParticleSystemFn", params = {} },
}
end
