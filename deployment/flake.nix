{
  description = "RedSocial — Deployment (Terraform + Ansible)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils, ... }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; config.allowUnfree = true; };
      in {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            terraform
            ansible
            awscli
          ];

          shellHook = ''
            echo "Deployment shell — Terraform + Ansible"
            echo "  Terraform: terraform plan/apply"
            echo "  Ansible: ansible-playbook"
          '';
        };
      }
    );
}
