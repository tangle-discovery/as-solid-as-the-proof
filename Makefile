all:
	python cad/build.py
	python cad/check_fit.py
	python cad/page_mesh.py
	python vehicles/make_starship.py
	python3 make.py vehicles/starship.json
viewer:            # only after changing page/view
	cd page && ([ -d node_modules ] || npm install) && node build.mjs
step:
	python cad/build.py --step
check:
	./check.sh
.PHONY: all viewer step check
