{
  pkgs,
  lib,
  ...
}: let
  home-lib = import ../lib {inherit lib;};
  inherit (home-lib) vscode;
  inherit (vscode) mkVsCode;

  vscodeConfig = mkVsCode {
    extensions = with pkgs.vscode-extensions; [
      rust-lang.rust-analyzer
    ];
  };
in
  lib.mkMerge [
    vscodeConfig
    {
      home.packages = with pkgs; [
        # keep-sorted start
        cargo
        cargo-binstall
        cargo-seek
        rust-analyzer
        rustfmt
        # keep-sorted end
      ];

      home.file.".cargo/config.toml" = lib.mkIf pkgs.stdenv.hostPlatform.isDarwin {
        text = ''
          [build]
          rustc-wrapper = "kache"

          [env]
          CC = "/usr/bin/clang"
          CXX = "/usr/bin/clang++"
        '';
      };

      programs = {
        nixvim = {
          lsp.servers.rust_analyzer.enable = true;
        };
      };
    }
  ]
