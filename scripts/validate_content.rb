#!/usr/bin/env ruby
# Lightweight checks for structured website content. Uses Ruby's standard library.
require "date"
require "yaml"

ROOT = File.expand_path("..", __dir__)
COLLECTION_REQUIREMENTS = {
  "_portfolio" => %w[title permalink date project_type academic_context completion_term excerpt paperurl],
  "_talks" => %w[title permalink date type venue summary],
  "_teaching" => %w[title permalink date term role course venue summary]
}.freeze
COURSE_STATUSES = %w[planned ongoing completed].freeze
CV_CODE_PATTERN = /\b(?:MATH|EDSTEM|EDUC|HIST)\s+[A-Z]?\d+[A-Z]*\b/
errors = []
permalinks = {}
pdf_references = {}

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
  Dir.glob(File.join(ROOT, directory, "*.md")).sort.each do |path|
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

Dir.glob(File.join(ROOT, "_pages", "*.{md,html}")).sort.each do |path|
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
end

%w[_portfolio _talks _teaching _pages _posts].each do |directory|
  Dir.glob(File.join(ROOT, directory, "*.{md,html}")).each do |path|
    relative = path.delete_prefix("#{ROOT}/")
    source = File.read(path)
    source.scan(%r!/files/([^?\s"'<>}]+\.pdf)(?:[?#][^\s"'<>}]*)?!i) do |match|
      pdf_references[match.first] ||= []
      pdf_references[match.first] << relative
    end
  end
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
  coursework_section = latex_source[/\\section\{Selected Mathematics Coursework\}(.*?)\\section\{Talks\}/m, 1].to_s
  pdf_codes = coursework_section.scan(CV_CODE_PATTERN).map { |code| code.gsub(/\s+/, " ").strip }.uniq.sort
  selected_codes = selected_course_codes.uniq.sort
  errors << "CV selected course-code mismatch: source data #{selected_codes.join(', ')}; LaTeX #{pdf_codes.join(', ')}" unless selected_codes == pdf_codes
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
