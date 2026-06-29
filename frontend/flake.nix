{
  description = "RedSocial — Frontend (Vue + Vite + TypeScript)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils, ... }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
      in {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            nodejs_22
            pnpm
          ];

          shellHook = ''
            echo "Frontend dev shell — Node 22 + pnpm"
            echo "  Commands: pnpm dev | pnpm build | pnpm type-check"
          '';
        };
      }
    );
}
