{pkgs, ...}: {
  programs.gh = {
    enable = true;
    extensions = with pkgs; [
      gh-stack
      gh-pr-review
    ];
    gitCredentialHelper = {
      enable = true;
    };
    hosts = {
      "github.com" = {
        git_protocol = "ssh";
        user = "ApprenticeofEnder";
      };
    };
    settings = {
      git_protocol = "https";
      prompt = "enabled";

      aliases = {
        co = "pr checkout";
        pv = "pr view";
      };
    };
  };
}
