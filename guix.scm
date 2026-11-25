;;; guix.scm -- GNU Guix package definition for the BioHackrXiv index site
;;;
;;; index.biohackrxiv.org is a Jekyll site: 176 preprint records in _posts/, the
;;; meeting catalogue in _data/meetings.yml, and a GitHub workflow that builds it
;;; on every push.  This file builds the same site locally so it can be looked at
;;; before a push, without a Ruby install of one's own:
;;;
;;;   guix shell -f guix.scm -- index-web      serve on http://127.0.0.1:4000/
;;;   guix build -f guix.scm                   build the site into the store
;;;   guix shell -D -f guix.scm                jekyll, for `jekyll build' by hand
;;;
;;; Two plugins the site's _config.yml lists are not packaged in Guix
;;; (jekyll-paginate and jekyll/mastodon_webfinger), and Jekyll refuses to build
;;; when a plugin it is told about cannot be loaded.  So the local server uses
;;; _config.guix.yml, which narrows the plugin list to jekyll-feed and turns
;;; pagination off; the home page then lists every preprint on one page instead
;;; of seven at a time.  The published site keeps using the Gemfile, where all
;;; three are present -- see that file's header for the two-line package
;;; definition jekyll-paginate would need.
;;;
;;; The site is taken from this checkout rather than fetched: the repository has
;;; a remote, but the catalogue changes are local until they are pushed, and a
;;; site built from the working tree is what one wants to look at.  Replace
;;; %source with a git-fetch of the pushed commit when that matters.

(use-modules (gnu packages bash)
             (gnu packages ruby)           ;ruby, for GEM_PATH
             (gnu packages ruby-xyz)      ;jekyll, minima, jekyll-feed
             (guix build-system trivial)
             (guix gexp)
             (guix packages)
             ((guix licenses) #:prefix license:))

(define %this-directory
  (dirname (current-filename)))

(define %source
  (local-file %this-directory "bhxiv-index-checkout"
              #:recursive? #t
              ;; Not source: the git object database, the ai-memory store, and
              ;; everything the site's own scripts write (`cache/', `_site/',
              ;; the Jekyll cache and the QuickStatements export).
              #:select? (lambda (file stat)
                          (not (or (string-contains file "/.git/")
                                   (string-suffix? "/.git" file)
                                   (string-suffix? ".sqlite" file)
                                   (string-suffix? ".sqlite-db" file)
                                   (string-contains file "/_site/")
                                   (string-contains file "/.jekyll-cache/")
                                   (string-contains file "/cache/")
                                   (string-suffix? "quickstatements.csv" file))))))

(define bhxiv-index
  (package
    (name "bhxiv-index")
    (version "0.1.0")
    (source %source)
    (build-system trivial-build-system)
    (arguments
     (list
      #:modules '((guix build utils))
      #:builder
      #~(begin
          (use-modules (guix build utils))
          (let* ((out (assoc-ref %outputs "out"))
                 (src (assoc-ref %build-inputs "source"))
                 (site (string-append out "/share/bhxiv-index"))
                 (runner (string-append out "/bin/index-web")))
            (mkdir-p site)
            ;; What is not source was already left out by #:select? above.
            (copy-recursively src site)
            ;; The runner copies the read-only tree into a working directory
            ;; before serving it; this is where it finds the site.
            (substitute* (string-append site "/scripts/index-web")
              (("@SITE@") site))
            (mkdir-p (dirname runner))
            (copy-file (string-append site "/scripts/index-web") runner)
            (chmod runner #o555)
            (substitute* runner
              (("#!/bin/sh")
               (string-append "#!" #$(file-append bash-minimal "/bin/sh"))))))))
    ;; Propagated so that the profile `guix shell -f guix.scm' builds carries
    ;; jekyll and its plugins on GEM_PATH, which is the only way a Guix profile
    ;; can make a gem importable.  `ruby' itself has to be in that list: the
    ;; GEM_PATH search path is declared on the ruby package, so a profile
    ;; without one points at nothing and jekyll's own wrapper then looks only in
    ;; its own closure -- where the minima theme, being no dependency of
    ;; jekyll's, does not exist.
    (propagated-inputs (list ruby-3.3      ;the ABI the gem packages are built for
                             jekyll
                             ruby-jekyll-feed
                             ruby-minima
                             ruby-kramdown
                             ruby-rouge
                             ruby-webrick))   ;`jekyll serve' needs it on ruby 3
    (home-page "https://index.biohackrxiv.org/")
    (synopsis "The BioHackrXiv preprint index site")
    (description
     "Jekyll site listing the preprints BioHackrXiv has published and the
biohackathon meetings they belong to.  Building it produces the same pages that
GitHub Pages serves at index.biohackrxiv.org, including the JSON and XML feeds
and one page per meeting tag.")
    (license license:agpl3+)))

;; `guix build -f guix.scm' and `guix shell -f guix.scm' both use the last
;; expression of this file.
bhxiv-index
