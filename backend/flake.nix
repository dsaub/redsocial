{
  description = "RedSocial — Backend (FastAPI + Python 3.14)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils, ... }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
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
          src = ./.;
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
          ];

          shellHook = ''
            echo "Backend dev shell — Python 3.14"
            echo "  Commands: uv run python main.py | alembic upgrade head | ruff check src/"
          '';
        };

        packages.default = app;

        checks = {
          ruff = pkgs.stdenv.mkDerivation {
            name = "ruff-check";
            src = ./.;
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
