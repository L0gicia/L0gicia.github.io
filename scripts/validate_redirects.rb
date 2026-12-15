#!/usr/bin/env ruby
# Check built redirect pages against aliases declared in source front matter.
require "yaml"
require "date"
require "uri"
require "cgi"

root = File.expand_path("..", __dir__)
site = File.expand_path(ARGV.fetch(0, "_site"), root)
config = YAML.safe_load_file(ENV.fetch("SITE_CONFIG", File.join(root, "_config.yml")), permitted_classes: [Date, Time], aliases: true)
origin = config.fetch("url").to_s.sub(%r{/+\z}, "")
base = config.fetch("baseurl", "").to_s.sub(%r{/+\z}, "")
errors = []
count = 0
%w[_pages _posts _portfolio _talks _teaching _academic_records].each do |directory|
  Dir.glob(File.join(root, directory, "**", "*.{md,html}")).sort.each do |file|
    match = File.read(file).match(/\A---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|\z)/m)
    next unless match
    metadata = YAML.safe_load(match[1], permitted_classes: [Date, Time], aliases: true)
    next unless metadata.is_a?(Hash) && metadata["redirect_from"]
    canonical = metadata["permalink"]
    unless canonical.is_a?(String) && canonical.start_with?("/")
      errors << "#{file}: redirects require an explicit absolute-path permalink"
      next
    end
    expected = URI.parse("#{origin}#{base}#{canonical}")
    Array(metadata["redirect_from"]).each do |alias_path|
      count += 1
      unless alias_path.is_a?(String) && alias_path.start_with?("/") && !alias_path.split("/").include?("..")
        errors << "#{file}: invalid alias #{alias_path.inspect}"
        next
      end
      relative = alias_path.delete_prefix("/")
      output = if alias_path.end_with?("/")
                 File.join(site, relative, "index.html")
               elsif File.extname(relative).empty?
                 File.join(site, "#{relative}.html")
               else
                 File.join(site, relative)
               end
      unless File.file?(output)
        errors << "#{file}: missing generated redirect #{alias_path} (#{output})"
        next
      end
      html = File.read(output)
      canonical_link = html.match(/<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']/i)
      refresh = html.match(/<meta\s+http-equiv=["']refresh["']\s+content=["'][^"']*url=([^"']+)["']/i)
      begin
        targets = [canonical_link, refresh].map { |m| m && URI.join(expected.to_s, CGI.unescapeHTML(m[1])) }
        errors << "#{file}: #{alias_path} does not redirect to #{expected}" unless targets.all? { |target| target == expected }
      rescue URI::InvalidURIError
        errors << "#{file}: invalid redirect target in #{alias_path}"
      end
    end
  end
end
abort errors.join("\n") unless errors.empty?
puts "Validated #{count} generated redirects against canonical front matter."
