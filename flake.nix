{
  description = "RedSocial — Full-stack social network";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils, ... }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; config.allowUnfree = true; };
        python = pkgs.python314;

        pythonEnv = python.withPackages (ps: with ps; [
          alembic
          asyncpg
          bcrypt
          boto3
          fastapi
          filetype
          gunicorn
          psycopg2
          pyjwt
          sqlalchemy
          uvicorn
          python-dotenv
        ]);

        app = pkgs.stdenv.mkDerivation {
          pname = "redsocial-backend";
          version = "0.1.0";
          src = ./backend;
          dontBuild = true;
          installPhase = ''
            mkdir -p $out/app
            cp -r src $out/app/src
            cp main.py alembic.ini $out/app/
            cp -r migrations $out/app/migrations
          '';
        };
      in {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            pythonEnv
            uv
            ruff
            postgresql
            terraform
            ansible
            awscli
          ];

          shellHook = ''
            echo "RedSocial dev shell — Python 3.14 + Terraform + Ansible"
            echo "  Commands: python main.py | alembic upgrade head | ruff check src/"
            echo "  Terraform: terraform plan/apply (en terraform/)"
            echo "  Ansible: ansible-playbook (en ansible/)
          '';
        };

        packages.default = app;

        checks = {
          ruff = pkgs.stdenv.mkDerivation {
            name = "ruff-check";
            src = ./backend;
            dontBuild = true;
            nativeBuildInputs = [ pkgs.ruff ];
            installPhase = ''
              cp -r "$src" /build/src
              chmod -R +w /build/src
              cd /build/src
              ruff check src/ --no-cache
              touch $out
            '';
          };
        };

        apps.default = {
          type = "app";
          program = "${pkgs.writeShellScriptBin "start-redsocial" ''
            exec ${pythonEnv}/bin/uvicorn src.app:app --host 0.0.0.0 --port "''${PORT:-8080}" --reload
          ''}/bin/start-redsocial";
        };
      }
    );
}
