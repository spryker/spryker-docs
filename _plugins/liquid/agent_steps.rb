module Jekyll
  # Renders the detailed steps of a guide as a collapsed block. The steps are written for AI agents,
  # which read them in the Markdown source of the page. js/customscripts.js keeps the headings of
  # this block out of the table of contents.
  class RenderAgentSteps < Liquid::Block
    def render(context)
      # The blank lines let CommonMark process the Markdown inside the HTML block.
      "<details class=\"agent-steps\">\n<summary>Installation steps for AI agents</summary>\n\n#{super}\n\n</details>\n"
    end
  end
end

Liquid::Template.register_tag('agent_steps', Jekyll::RenderAgentSteps)
