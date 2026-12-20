---------------------------- MODULE MergeGate ----------------------------
(* Model of Conductor's merge gate for one pull request whose task         *)
(* requires a review (ADR 0011: a native review of the head, read by       *)
(* linked-task). Record: #186. Practice: ADR 0019.                         *)
(*                                                                         *)
(* What is modelled:                                                       *)
(* - the pull_request run of linked-task, the run the merge follows (#142);*)
(* - the pull_request_review run, which re-runs the pull_request run on    *)
(*   the same head when the two disagree (#142, #155);                     *)
(* - pushes, reviews of the head (approve or request changes), the merge;  *)
(* - an early exit of the review run before it compares the two (#164).    *)
(*                                                                         *)
(* Out of scope: every other rule of linked-task (the closing keyword,     *)
(* status:ready, who readied, qa:required, bot authors, two pull requests  *)
(* on one head), the verify check, more than one pull request, more than   *)
(* one reviewer, dismissed reviews, a failed or cancelled re-run, and      *)
(* liveness (nothing here says a pull request ever merges). The gate is    *)
(* reduced to "the newest review is an approval of this head".             *)
(*                                                                         *)
(* Configs (specs/check.sh runs each; a name ending in _fails must report  *)
(* the violation its "Violates:" line names):                              *)
(* - MC_fixed.cfg           holds: the early exit re-runs a green run;     *)
(* - MC_bug164_fails.cfg    the fail-open #164 describes;                  *)
(* - MC_window_fails.cfg    a merge while the review run is in flight,     *)
(*                          which #164 lists as a non-goal.                *)
EXTENDS Naturals

CONSTANTS MaxPushes,      \* bound on pushes, to keep the model finite
          FixEarlyExit    \* TRUE = #164 fixed: an early exit re-runs a green pull_request run

VARIABLES head,          \* current head commit (0, 1, 2, ...)
          prSha, prRun,  \* the pull_request run: its commit and "pending" | "pass" | "fail"
          revSha, revV,  \* newest review: commit and "none" | "approve" | "changes"
          rrSha, rr,     \* review-event run: commit and "idle" | "running" | "done" | "early"
          merged, mergedOverChanges

vars == <<head, prSha, prRun, revSha, revV, rrSha, rr, merged, mergedOverChanges>>

Gate(sha) == revSha = sha /\ revV = "approve"   \* what linked-task concludes for sha

Init == /\ head = 0 /\ prSha = 0 /\ prRun = "pending"
        /\ revSha = 0 /\ revV = "none"
        /\ rrSha = 0 /\ rr = "idle"
        /\ merged = FALSE /\ mergedOverChanges = FALSE

PrRunFinish == /\ prRun = "pending"
               /\ prRun' = IF Gate(prSha) THEN "pass" ELSE "fail"
               /\ UNCHANGED <<head, prSha, revSha, revV, rrSha, rr, merged, mergedOverChanges>>

Push == /\ ~merged /\ head < MaxPushes
        /\ head' = head + 1 /\ prSha' = head + 1 /\ prRun' = "pending"
        /\ UNCHANGED <<revSha, revV, rrSha, rr, merged, mergedOverChanges>>

SubmitReview(v) == /\ ~merged /\ rr # "running"
                   /\ revSha' = head /\ revV' = v
                   /\ rrSha' = head /\ rr' = "running"
                   /\ UNCHANGED <<head, prSha, prRun, merged, mergedOverChanges>>

\* Normal end: wait for the pull_request run on the same head, re-run it if it disagrees.
ReviewRunFinish == /\ rr = "running"
                   /\ (prSha = rrSha) => prRun # "pending"
                   /\ rr' = "done"
                   /\ prRun' = IF prSha = rrSha /\ ((prRun = "pass") # Gate(rrSha))
                                 THEN "pending" ELSE prRun
                   /\ UNCHANGED <<head, prSha, revSha, revV, rrSha, merged, mergedOverChanges>>

\* One of the early sys.exit(1) paths, e.g. a transient lookup failure (#164).
ReviewRunEarlyExit == /\ rr = "running"
                      /\ rr' = "early"
                      /\ prRun' = IF FixEarlyExit /\ prSha = rrSha /\ prRun = "pass"
                                    THEN "pending" ELSE prRun
                      /\ UNCHANGED <<head, prSha, revSha, revV, rrSha, merged, mergedOverChanges>>

Merge == /\ ~merged /\ prSha = head /\ prRun = "pass"
         /\ merged' = TRUE
         /\ mergedOverChanges' = (revSha = head /\ revV = "changes")
         /\ UNCHANGED <<head, prSha, prRun, revSha, revV, rrSha, rr>>

Next == \/ PrRunFinish \/ Push \/ ReviewRunFinish \/ ReviewRunEarlyExit \/ Merge
        \/ \E v \in {"approve", "changes"} : SubmitReview(v)

Spec == Init /\ [][Next]_vars

TypeOK == /\ head \in 0..MaxPushes /\ prRun \in {"pending", "pass", "fail"}
          /\ revV \in {"none", "approve", "changes"} /\ rr \in {"idle", "running", "done", "early"}

(* Once the review run has ended, the required check is never green on a head *)
(* whose newest review requests changes. #164 says this fails open.            *)
NoGreenOverChangesAfterReviewRun ==
    (~merged /\ rr \in {"done", "early"} /\ rrSha = head /\ prSha = head
             /\ revSha = head /\ revV = "changes") => prRun # "pass"

(* Stronger: nothing ever merges over a request for changes on its head.       *)
(* The window while the re-run is in flight is a stated non-goal of #164.      *)
NoMergeOverChanges == ~mergedOverChanges
=============================================================================
