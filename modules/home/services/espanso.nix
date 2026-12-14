{...}: let
  matches = [
    {
      trigger = ":date";
      replace = "{{currentdate}}";
    }
    {
      trigger = ":dmdy";
      replace = "{{currentdate_mdy}}";
    }
    {
      trigger = ":ddmy";
      replace = "{{currentdate_dmy}}";
    }
    {
      trigger = ":ealias";
      form = ''
        [[username]]@[[domain]]
      '';
      form_fields = {
        domain = {
          default = "public.robertbabaev.tech";
        };
      };
    }
    {
      regex = "(?i):gg";
      replace = "gg, gl next!";
    }
    {
      regex = "(?i):gwp";
      replace = "ggwp, gl next!";
    }
    {
      trigger = ":go";
      replace = "Go ahead.";
    }
    {
      trigger = ":pr-review";
      form = ''
        /grill-with-docs /pr-review [[url]]
      '';
    }
    {
      trigger = ":pr-respond";
      form = ''
        /grill-with-docs /pr-review [[url]]

        Verify all comments.
      '';
    }
  ];
  global_vars = [
    {
      name = "currentdate";
      type = "date";
      params = {format = "%Y-%m-%d";};
    }
    {
      name = "currentdate_mdy";
      type = "date";
      params = {format = "%m/%d/%Y";};
    }
    {
      name = "currentdate_dmy";
      type = "date";
      params = {format = "%d/%m/%Y";};
    }
  ];
in {
  services.espanso = {
    enable = true;
    matches = {
      base = {
        inherit matches;
      };
      global_vars = {
        inherit global_vars;
      };
    };
  };
}
