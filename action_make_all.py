"""Populate parts and run SCAD, SolidCraft and the existing project actions."""

def main(**kwargs):
    kwargs["run_oomp_populate"] = True

    kwargs["run_oomp"] = True

    kwargs["run_action"] = True
    #kwargs["run_action"] = False

    kwargs["run_scad"] = True
    # True: native recipe; False: off; "working_scad": share SCAD definitions.
    kwargs.setdefault("run_solidcraft", "working_scad")

    kwargs["run_svg"] = True
    kwargs.setdefault("render_blender", True)

    kwargs["generate_stl"] = True

    # Rebuild native CAD and all selected exports from the recipe every run.
    kwargs["export_extras"] = kwargs.get("export_extras", True)  # STEP and PNG previews.
    kwargs["export_stl"] = kwargs.get("export_stl", True)
    kwargs["verify_solidcraft"] = kwargs.get("verify_solidcraft", False)

    import working
    working.run(**kwargs)
    from helper._framework.discovery import ROOT
    from helper._framework.documentation import generate_documentation
    generate_documentation(ROOT)
    from action_generate_readmes import generate
    generate(ROOT, render=kwargs.get("render_blender", True))

if __name__ == '__main__':
    kwargs = {}
    main(**kwargs)
