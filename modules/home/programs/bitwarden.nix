{pkgs, ...}: {
  home.packages = with pkgs; [
    bitwarden-cli
    bitwarden-desktop
  ];

  programs.fish.shellAliases = {
    bw-unlock = "set -gx BW_SESSION \"$(bw unlock --passwordfile ~/.secret/bw-password --raw)\"";
  };
}
