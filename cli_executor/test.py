from config import SSHConfig

def show_config_and_validate():
    cfg = SSHConfig.from_env()
    print("Loaded config:", cfg)
    cfg.validate()
    print("Config is valid\n")

if __name__ == "__main__":
    show_config_and_validate()



    