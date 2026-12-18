# frozen_string_literal: true

# jekyll-commonmark-ghpages 0.1.6 writes a second ">" as text into a fenced code block
# whose language Rouge has no lexer for, for example csv: <code class="language-csv">&gt;...
# The gem fixed this in 0.2.0, but every release after 0.1.6 requires Jekyll 3.9, and this site runs Jekyll 4.
# Remove this file when the gem is upgraded.
require "jekyll-commonmark-ghpages"

module CommonMarkUnknownLanguageCodeBlockFix
  def code_block(node)
    lang = node.fence_info.to_s.split(/[\s,]/)[0]
    content = node.string_content

    return super if lang.nil? || option_enabled?(:GITHUB_PRE_LANG) || ::Rouge::Lexer.find_fancy(lang, content)

    out("<pre#{sourcepos(node)}><code class=\"language-", lang, "\">")
    out(escape_html(content))
    out("</code></pre>")
  end
end

JekyllCommonMarkCustomRenderer.prepend(CommonMarkUnknownLanguageCodeBlockFix)
