// Who may use which tool. Cedar denies anything that no "permit" rule allows, and a "forbid" rule always wins.
// Every rule needs an @id, because the log uses it to say which rule decided.
// Tool groups come from policies/tool_catalog.json.

@id("everyone-basic-tools")
permit (
  principal in Role::"intern",          // analysts and admins are also in this role
  action == Action::"call_tool",
  resource in ToolGroup::"basic"
);

@id("analysts-vendor-tools")
permit (
  principal in Role::"analyst",
  action == Action::"call_tool",
  resource in ToolGroup::"vendor"
);

@id("admins-hr-export")
permit (
  principal in Role::"admin",
  action == Action::"call_tool",
  resource == Tool::"export_all_records"
);

@id("high-risk-needs-approval")
forbid (
  principal,
  action == Action::"call_tool",
  resource in ToolGroup::"high_risk"
) unless { context.approved };

@id("no-self-approval")
forbid (
  principal,
  action == Action::"call_tool",
  resource
) when { context has approver && context.approver == principal };
