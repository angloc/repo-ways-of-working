package doccheck

import (
	"regexp"
	"slices"
	"strings"
)

const checksums = "SHA256SUMS"

var platformEntry = regexp.MustCompile("(?m)^\\* `([^`]+)` - ")

// matches compares a file with an entry. An entry that ends in `/` stands for the files beneath the
// directory.
func matches(entry, file string) bool {
	return file == entry || strings.HasSuffix(entry, "/") && strings.HasPrefix(file, entry)
}

// deliverables applies rule 9.
func (c *checker) deliverables() {
	files := c.conceptFiles("platforms")
	if len(files) == 0 {
		if len(c.dist) > 0 {
			c.fail(9, "dist", "dist/ holds files but there is no platforms concept")
		}
		return
	}
	var entries []string
	for _, file := range files {
		text, _ := c.read(file)
		for _, match := range platformEntry.FindAllStringSubmatch(text, -1) {
			entries = append(entries, strings.ReplaceAll(match[1], "<version>", c.version))
		}
	}
	built := slices.DeleteFunc(slices.Clone(c.dist), func(file string) bool { return file == checksums })
	if len(built) > 0 && len(built) == len(c.dist) {
		c.fail(9, "dist", "%s is missing", checksums)
	}
	for _, file := range built {
		if !slices.ContainsFunc(entries, func(entry string) bool { return matches(entry, file) }) {
			c.fail(9, "dist/"+file, "the file is not listed in platforms")
		}
	}
	for _, entry := range entries {
		if !slices.ContainsFunc(built, func(file string) bool { return matches(entry, file) }) {
			c.fail(9, "dist/"+entry, "platforms lists a deliverable that dist/ lacks")
		}
	}
}
