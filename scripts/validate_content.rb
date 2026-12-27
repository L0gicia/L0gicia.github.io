#!/usr/bin/env ruby
# Lightweight checks for structured website content. Uses Ruby's standard library.
require "date"
require "yaml"

ROOT = File.expand_path("..", __dir__)
COLLECTION_REQUIREMENTS = {
  "_portfolio" => %w[title permalink date project_type academic_context completion_term excerpt paperurl],
  "_talks" => %w[title permalink date type venue summary],
  "_teaching" => %w[title permalink date term role course venue summary],
  "_academic_records" => %w[title permalink section_ids]
}.freeze
COURSE_STATUSES = %w[planned ongoing completed].freeze
WORK_STAGES = %w[project preprint publication].freeze
CV_CODE_PATTERN = /\A(?:[A-Z][A-Z0-9-]*\s+)?[A-Z0-9]+\z/
errors = []
permalinks = {}
pdf_references = {}
work_ids = {}
redirects = {}

def front_matter(path)
  source = File.read(path)
  match = source.match(/\A---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|\z)/m)
  return [nil, "missing YAML front matter"] unless match

  metadata = YAML.safe_load(match[1], permitted_classes: [Date, Time], aliases: true)
  return [nil, "front matter must be a YAML mapping"] unless metadata.is_a?(Hash)

  [metadata, nil]
rescue Psych::Exception => e
  [nil, "invalid YAML: #{e.message.lines.first.strip}"]
end

def add_local_pdf_reference(refs, path, value)
  return unless value.is_a?(String) && value.match?(/\.pdf(?:[?#].*)?\z/i)
  return if value.match?(%r{\Ahttps?://}i)

  match = value.match(%r{(?:\A/|\A\.\.?/)?files/([^?#]+)}i)
  return unless match

  refs[match[1]] ||= []
  refs[match[1]] << path
end

COLLECTION_REQUIREMENTS.each do |directory, required|
  Dir.glob(File.join(ROOT, directory, "**", "*.md")).sort.each do |path|
    relative = path.delete_prefix("#{ROOT}/")
    metadata, parse_error = front_matter(path)
    if parse_error
      errors << "#{relative}: #{parse_error}"
      next
    end

    required.each do |key|
      errors << "#{relative}: missing required metadata '#{key}'" if metadata[key].nil? || metadata[key].to_s.strip.empty?
    end

    if (date = metadata["date"])
      begin
        Date.parse(date.to_s)
      rescue Date::Error
        errors << "#{relative}: invalid date '#{date}'"
      end
    end

    if (permalink = metadata["permalink"])
      normalized = "/#{permalink.to_s.sub(%r{\A/+}, "").sub(%r{/+\z}, "")}/"
      if permalinks.key?(normalized)
        errors << "#{relative}: duplicate permalink #{normalized} (also #{permalinks[normalized]})"
      else
        permalinks[normalized] = relative
      end
    end

    %w[paperurl pdfurl].each { |key| add_local_pdf_reference(pdf_references, relative, metadata[key]) }

    if directory == "_academic_records"
      sections = Array(metadata["section_ids"]).map(&:to_s)
      errors << "#{relative}: provide at least one section id" if sections.empty?
      if metadata["work_id"]
        work_id = metadata["work_id"].to_s.strip
        errors << "#{relative}: duplicate work_id #{work_id} (also #{work_ids[work_id]})" if work_ids.key?(work_id)
        work_ids[work_id] = relative
      end
      Array(metadata["lifecycle"]).each do |stage|
        next unless stage.is_a?(Hash)
        value = stage["stage"].to_s
        errors << "#{relative}: unsupported lifecycle stage '#{value}' (use #{WORK_STAGES.join(', ')})" unless WORK_STAGES.include?(value)
      end
    end

    Array(metadata["redirect_from"]).each do |old_path|
      normalized = "/#{old_path.to_s.sub(%r{\A/+}, "").sub(%r{/+\z}, "")}/"
      if redirects.key?(normalized)
        errors << "#{relative}: duplicate redirect #{normalized} (also #{redirects[normalized]})"
      else
        redirects[normalized] = relative
      end
    end
  end
end

Dir.glob(File.join(ROOT, "_posts", "*.md")).sort.each do |path|
  metadata, parse_error = front_matter(path)
  next if parse_error
  relative = path.delete_prefix("#{ROOT}/")
  if (permalink = metadata["permalink"])
    normalized = "/#{permalink.to_s.sub(%r{\A/+}, "").sub(%r{/+\z}, "")}/"
    if permalinks.key?(normalized)
      errors << "#{relative}: duplicate permalink #{normalized} (also #{permalinks[normalized]})"
    else
      permalinks[normalized] = relative
    end
  end
end

Dir.glob(File.join(ROOT, "_pages", "**", "*.{md,html}")).sort.each do |path|
  metadata, parse_error = front_matter(path)
  next if parse_error # Pages without a permalink still participate in PDF checks below.

  relative = path.delete_prefix("#{ROOT}/")
  if (permalink = metadata["permalink"])
    normalized = "/#{permalink.to_s.sub(%r{\A/+}, "").sub(%r{/+\z}, "")}/"
    if permalinks.key?(normalized)
      errors << "#{relative}: duplicate permalink #{normalized} (also #{permalinks[normalized]})"
    else
      permalinks[normalized] = relative
    end
  end
  %w[paperurl pdfurl].each { |key| add_local_pdf_reference(pdf_references, relative, metadata[key]) }
  Array(metadata["redirect_from"]).each do |old_path|
    normalized = "/#{old_path.to_s.sub(%r{\A/+}, "").sub(%r{/+\z}, "")}/"
    if redirects.key?(normalized)
      errors << "#{relative}: duplicate redirect #{normalized} (also #{redirects[normalized]})"
    else
      redirects[normalized] = relative
    end
  end
end

redirects.each do |old_route, source|
  if permalinks.key?(old_route)
    errors << "#{source}: redirect #{old_route} conflicts with canonical route from #{permalinks[old_route]}"
  end
end

%w[_portfolio _talks _teaching _academic_records _pages _posts].each do |directory|
  Dir.glob(File.join(ROOT, directory, "**", "*.{md,html}")).each do |path|
    relative = path.delete_prefix("#{ROOT}/")
    source = File.read(path)
    source.scan(%r!/files/([^?\s"'<>}]+\.pdf)(?:[?#][^\s"'<>}]*)?!i) do |match|
      pdf_references[match.first] ||= []
      pdf_references[match.first] << relative
    end
  end
end

sections_path = File.join(ROOT, "_data", "academic_sections.yml")
begin
  sections = YAML.safe_load_file(sections_path, permitted_classes: [Date, Time], aliases: true)
  sections = [] unless sections.is_a?(Array)
  ids = sections.map { |section| section.is_a?(Hash) ? section["id"].to_s : "" }
  errors << "_data/academic_sections.yml: section ids must be nonempty and unique" if ids.any?(&:empty?) || ids.uniq.size != ids.size
  pages_by_section = Hash.new { |hash, key| hash[key] = [] }
  Dir.glob(File.join(ROOT, "_pages", "**", "*.{md,html}")).each do |path|
    metadata, parse_error = front_matter(path)
    next if parse_error || metadata["section_id"].nil?
    pages_by_section[metadata["section_id"].to_s] << path.delete_prefix("#{ROOT}/")
  end
  nav_orders = []
  sections.each do |section|
    next unless section.is_a?(Hash)
    id = section["id"].to_s
    if section["active"] == true
      errors << "_data/academic_sections.yml: active section '#{id}' must map to exactly one page with section_id" unless pages_by_section[id].size == 1
      if section["nav_order"]
        nav_orders << section["nav_order"].to_i
        page_metadata, = front_matter(File.join(ROOT, pages_by_section[id].first)) unless pages_by_section[id].empty?
        errors << "_data/academic_sections.yml: navigable section '#{id}' needs a page title or navigation_label" if pages_by_section[id].empty? || (page_metadata["title"].to_s.empty? && page_metadata["navigation_label"].to_s.empty?)
      end
    elsif pages_by_section.key?(id)
      errors << "_data/academic_sections.yml: inactive section '#{id}' must not have a production page"
    end
    errors << "_data/academic_sections.yml: unsupported source for '#{id}'" unless %w[portfolio talks teaching coursework cv academic_records].include?(section["source"].to_s)
  end
  errors << "_data/academic_sections.yml: navigation order values must be unique" unless nav_orders.uniq.size == nav_orders.size
  sections_by_id = sections.select { |section| section.is_a?(Hash) }.to_h { |section| [section["id"].to_s, section] }
  Dir.glob(File.join(ROOT, "_academic_records", "**", "*.md")).each do |path|
    metadata, parse_error = front_matter(path)
    next if parse_error
    Array(metadata["section_ids"]).each do |id|
      entry = sections_by_id[id.to_s]
      errors << "#{path.delete_prefix("#{ROOT}/")}: unknown section id '#{id}'" unless entry
      errors << "#{path.delete_prefix("#{ROOT}/")}: section '#{id}' is not active" if entry && entry["active"] != true
    end
  end
rescue Psych::Exception => e
  errors << "_data/academic_sections.yml: invalid YAML: #{e.message.lines.first.strip}"
end

coursework_path = File.join(ROOT, "_data", "coursework.yml")
begin
  coursework = YAML.safe_load_file(coursework_path, permitted_classes: [Date, Time], aliases: true)
  unless coursework.is_a?(Array)
    errors << "_data/coursework.yml: expected a list of category blocks"
    coursework = []
  end
  coursework_codes = []
  selected_course_codes = []
  coursework.each_with_index do |block, index|
    prefix = "_data/coursework.yml category #{index + 1}"
    unless block.is_a?(Hash)
      errors << "#{prefix}: expected a mapping"
      next
    end
    status = block["status"].to_s
    errors << "#{prefix}: invalid status '#{status}' (use #{COURSE_STATUSES.join(', ')})" unless COURSE_STATUSES.include?(status)
    Array(block["courses"]).each do |course|
      next unless course.is_a?(Hash)
      code = course["code"].to_s.strip
      coursework_codes << code unless code.empty?
      if course.key?("cv") && ![true, false].include?(course["cv"])
        errors << "#{prefix}: course cv inclusion must be true or false"
      end
      if course.key?("mathematical_topics")
        topics = course["mathematical_topics"]
        allowed_topics = ["Logic", "Algebra and Number Theory", "Analysis"]
        unless topics.is_a?(Array) && topics.all? { |topic| allowed_topics.include?(topic) } && topics.uniq == topics
          errors << "#{prefix}: mathematical_topics must be a list of distinct values from #{allowed_topics.join(', ')}"
        end
      end
      selected_course_codes << code if course["cv"] == true && !code.empty?
    end
  end
rescue Psych::Exception => e
  errors << "_data/coursework.yml: invalid YAML: #{e.message.lines.first.strip}"
  coursework_codes = []
  selected_course_codes = []
end

web_cv_path = File.join(ROOT, "_pages/cv.md")
if !File.file?(web_cv_path) || !File.read(web_cv_path).include?('where: "cv", true')
  errors << "_pages/cv.md: CV must render selected collection records from shared metadata"
end
latex_path = File.join(ROOT, "files/cv.tex")
if !File.file?(latex_path)
  errors << "files/cv.tex: generated CV source is missing"
else
  latex_source = File.read(latex_path)
  coursework_section = latex_source[/\\section\{Selected Mathematics Coursework\}(.*?)(?:\\section\{Talks\}|\\section\{Teaching \\& Academic Service\})/m, 1].to_s
  pdf_codes = coursework_section.scan(/\\textbf\{([^{}]+)\}/).flatten
    .select { |value| value.match?(CV_CODE_PATTERN) }
    .map { |code| code.gsub(/\s+/, " ").strip.sub(/\AMATH\s+/, "") }.uniq.sort
  selected_codes = selected_course_codes.uniq.sort
  display_codes = selected_codes.map { |code| code.sub(/\AMATH\s+/, "") }.sort
  errors << "CV selected course-code mismatch: source data display labels #{display_codes.join(', ')}; LaTeX #{pdf_codes.join(', ')}" unless display_codes == pdf_codes
  unknown = selected_codes - coursework_codes
  errors << "CV course codes absent from _data/coursework.yml: #{unknown.join(', ')}" unless unknown.empty?
end

pdf_references.each do |filename, sources|
  file_path = File.join(ROOT, "files", filename)
  errors << "missing local PDF files/#{filename} (referenced by #{sources.uniq.join(', ')})" unless File.file?(file_path)
end

unless errors.empty?
  warn "Content validation failed:"
  errors.each { |error| warn " - #{error}" }
  exit 1
end

puts "Content validation passed: #{permalinks.size} unique permalinks, #{pdf_references.size} local PDFs, valid coursework statuses, and synchronized CV course codes."
