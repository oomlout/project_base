import copy
import working_scad

def main(**kwargs):
    kwargs["run_oomp_populate"] = True

    kwargs["run_oomp"] = True
    kwargs["wait_for_completion"] = True

    kwargs["run_action"] = True
    #kwargs["run_action"] = False

    kwargs["run_scad"] = True

    kwargs["generate_stl"] = False

    import working
    working.run(**kwargs)
    from action_generate_readmes import generate
    generate()

if __name__ == '__main__':
    kwargs = {}
    main(**kwargs)
