# Presentation script: about 28 minutes, 5 speakers

Deck: https://claude.ai/artifact/LeTMK5swRpFufCUMfJpXXf (each slide's speaker notes hold the same text; download as PowerPoint from the deck's Share/Export menu).

| Speaker | Slides | Part | Spoken length |
|---|---|---|---|
| Atharva | 1–8 | Video encoding, QP, lookahead; problem, research question, three levels, related work | ~6 min |
| Ahhana | 9–14 | Data and metric, how an episode runs, baselines, evaluation, value of lookahead, scene cuts | ~6 min |
| Aayush | 15–19 | RL and imitation algorithms, R3, test and test2 results, how it wins | ~5 min |
| Sara | 20–23 | Stream level: rules A and B, RL vs each rule, PID-Lagrangian PPO | ~4 min |
| Pavneet | 24–30 | Live channel and its controllers, il_ppo results, limits, where RL helps / a rule suffices, conclusion | ~7 min |

# Atharva

## Slide 1: How much lookahead does learned video rate control need?

(about 20 seconds on this slide). Good morning everyone. We are Atharva, Ahhana, Aayush, Sara and Pavneet, and our project asks one question: when a video encoder decides how many bits each frame gets, how much does it help to look ahead at future frames, and when does reinforcement learning actually beat a well-tuned hand-designed controller? We will each take four to five minutes. I will set up the problem, Ahhana will cover our setup and the value of lookahead, Aayush the per-frame RL result, Sara the stream level, and Pavneet the live-streaming setting and our conclusions.

## Slide 2: How a video encoder compresses a clip

(about 1 minute). Before the problem, a minute on how an encoder works. Video is cut into groups of pictures, or GOPs. In our study a GOP is 30 frames: the first is an I frame, coded on its own like a still image, and the other 29 are P frames. Each P frame is split into blocks, and for every block the encoder finds where it came from in the previous frame and copies it, shifted by a motion vector. What the prediction misses, the residual, is transformed and then divided by a step size. That step size is set by the quantization parameter, the QP: every six QP steps doubles it, so a higher QP throws away more detail. The rounded values are then entropy-coded into bits. Because every GOP starts with an I frame, it can be decoded independently, which is why GOPs are the natural unit for a bit budget.

## Slide 3: QP trades bits for quality

(about 45 seconds). Here is what the QP does in practice. This is the same frame from that GOP, encoded with x264 using our settings. At QP 22 the whole 30-frame GOP takes 38 kilobytes and the picture is sharp, with a PSNR of 43 dB. At QP 44 it takes only 4 kilobytes, ten times less, but the picture is blurred and blocky and the PSNR drops by 14 dB. PSNR, peak signal-to-noise ratio, just measures the pixel error against the original in decibels; higher is better, and it is our main quality measure. Rate control is the part of the encoder that picks the QP of every frame, so the GOP lands on its bit budget with the best possible quality.

## Slide 4: Deciding frame t with k frames of lookahead

(about 1 minute). This picture is the decision every rate controller makes. Each bar is one frame of the GOP, and its height is the frame’s first-pass cost: a fast, rough encode run ahead of the real one that tells you roughly how many bits each frame will need. The tall bar on the left is the I frame. The grey frames are already coded, and the budget bar on top shows how much is spent and how much is left. Frame t, in orange, is the one being decided now. With a lookahead of k frames, the controller also sees the costs of the next k frames, in blue: here k is five and it can see a scene cut coming. Everything after that is unknown. The encoders’ built-in rate control, called ABR with a VBV buffer, aims at an average bitrate and limits how many bits can pile up in a buffer. x264 and x265 also have tools called MB-tree and adaptive quantization that move bits between blocks inside frames; we turn them off so that lookahead is used only for hitting the budget.

## Slide 5: Every frame needs a quantization parameter

(about 1 minute). Every video encoder has to choose a quantization parameter, or QP, for every frame. A lower QP spends more bits and gives higher quality. The hard part is that frames are predicted from earlier frames, so bits spent early also improve the frames that follow, and the encoder has to fit the whole segment into a fixed bit budget. Production encoders use a lookahead buffer: a quick first pass over upcoming frames. But lookahead is not free. At 30 frames per second, every frame you look ahead adds 33 milliseconds of delay. How much of it to pay for is usually decided by experience, not measurement.

## Slide 6: ATHARVA · OUR RESEARCH QUESTION

(about 45 seconds). So our research question, fixed in the proposal, is this. Imagine an offline search that sees a whole group of pictures, a GOP, and tries hundreds of real encodes to find the best QP plan. That search is much better than any controller, but it cannot run live. How much of its gain can a single-pass policy recover, and how does that change with k, the number of future frames the policy is allowed to see? We go from k equals zero, strictly causal, up to the whole GOP. Second: where does reinforcement learning actually help, compared with a controller that a human tuned carefully?

## Slide 7: We study rate control at three levels

(about 1 minute). We study the question at three levels, and the rest of the talk follows them. Level one is the proposal’s setting: one GOP of 30 frames with a fixed budget, where the policy picks a QP per frame and we vary the lookahead from zero to 29 frames. Ahhana and Aayush cover this level. Level two zooms out: several GOPs share one budget, which is what on-demand encoding looks like, and the decision is how to split the budget across GOPs. Sara covers that. Level three adds a network: the bits have to leave through a time-varying channel and a sender buffer with a latency cap, so if you send too much, the sender queue overflows, which we count as a stall. Pavneet covers that. Moving up, the horizon gets longer and the state harder to model, which is where RL helps most.

## Slide 8: What prior work does, and what we add

(about 1 minute 15 seconds). The closest prior work comes from Google’s VP9 encoder. Mao and colleagues learned rate control by imitating the plans of an offline search, and Mandhane and colleagues trained a MuZero agent, which plans with a learned model and is rewarded for beating its own earlier results. Both work in a two-pass setting where the whole clip is known. In adaptive streaming, BOLA picks bitrates from the buffer level, MPC plans a few segments ahead with a throughput forecast, and Pensieve learns the choice with RL; that literature gave us the channel and buffer model and the MPC baseline for our live setting. We add three things. First, we control lookahead explicitly and measure what it is worth. Second, we separate what imitation of the search gives from what RL interaction adds on top. Third, our budgets and starting QPs use only what a real two-pass or live encoder would know. With that, I will hand over to Ahhana, who will explain our setup and what lookahead is worth.


# Ahhana

## Slide 9: One dataset, real encoders, one metric

(about 1 minute). Thanks, Atharva. Our development dataset has 109 clips from Blender open movies, Xiph, UVG and YouTube user-generated content, cut into 1,042 GOPs of 30 frames. We split by source, so no film or uploader appears in both training and test. We later added an independent test set of 93 clips, which Aayush will come back to. Everything is encoded with the real x264 and x265 encoders. Our metric is one number in decibels. We take the PSNR the episode reaches and subtract the PSNR that a constant QP would reach at exactly the same budget. Then we subtract 0.17 dB for every percent over budget, so overspending is never free. A score of zero means as good as a constant QP that spends exactly the budget.

## Slide 10: One episode: one GOP, one budget, 30 decisions

(about 1 minute). Here is how one experiment runs, which is also how we set it up as a reinforcement-learning problem. One episode is one GOP with one budget. At every frame the policy sees a state: how many bits it has spent, how much budget is left, its recent QPs and what they cost, and the first-pass costs of the current frame and the next k frames. It chooses the QP of that frame, which is the action. Then the real x264 or x265 encoder codes the frame, and the bits and PSNR it returns update the state for the next frame. After 30 frames the episode ends and gets one score, which is also the RL reward. Each GOP is tested at four budget levels: the clip’s average bits per GOP when the whole clip is coded at a constant QP of 24, 30, 36 or 42. That is roughly what a two-pass encoder knows after its first pass.

## Slide 11: Baselines inside a GOP, from weakest to strongest

(about 1 minute). These are the methods we compare inside a GOP. The constant QP that spends exactly the budget is our zero. The encoders’ own rate control, ABR with VBV, gets the same lookahead and a budget-sized buffer, and we tuned its target on validation so it is not handicapped. Our main baseline is a tuned controller: it keeps a simple model of how many bits a frame costs at each QP, based on the first-pass costs, updates it after every coded frame, and picks the QP that would spend exactly the remaining budget. It has 11 parameters, all tuned on validation. At the top is the hindsight search: it sees the whole GOP and hill-climbs over the 30 QPs with about 600 real encodes. It cannot run live, but it tells us how much is possible and its plans are what our learners imitate. The learned policies are Aayush’s part.

## Slide 12: Realistic budgets, one pre-registered test

(about 1 minute). Two design rules matter for trusting the numbers. First, every controller only knows what a real encoder would know. In the on-demand settings, the budget is the clip’s average cost, which is what a two-pass encoder knows after its first pass, not the cost of the GOP being coded. In the live setting there is no first pass, so the budget comes from one fixed bitrate ladder fitted on training clips. The starting QP comes from a causal rate model and the previous GOP’s outcome. Second, the protocol: we select methods on folds of the training clips, confirm on validation, and then run the test set once, as written down in advance. The second test set, test2, was only ever used for evaluation. All intervals are 95 percent bootstrap intervals over clips, and a star in our tables means the interval excludes zero.

## Slide 13: Lookahead pays off early, then stops

(about 1 minute). Here is the first answer to our question. This is our tuned causal controller on the test set, by lookahead, for both encoders. Zero, the dashed line, is a constant QP that spends exactly the budget. Going from no lookahead to two frames is worth about 0.19 dB on x264 and 0.16 on x265. Going from two to five adds only a few hundredths, and beyond five frames at most a hundredth. So two to five frames, that is 67 to 167 milliseconds, buy almost all of lookahead’s value, in our setup with the encoders’ MB-tree and AQ turned off. The encoders’ own rate control is 1.2 to 1.6 dB below this controller at every k. The best plan the offline search finds is about 0.3 dB above zero, so no single-pass method reaches it, but the controller already captures about three quarters of the search’s gain over the encoder.

## Slide 14: Cut-triggered lookahead barely reduces frames read

(about 1 minute). Our proposal reviewer asked us to look at scene cuts separately, so we did. Around a cut, the offline search changes QP in a characteristic way, and almost half of that change happens before the cut, so it needs lookahead. For the controller, lookahead is worth about twice as much on GOPs with a cut, plus 0.38 dB versus plus 0.18 on stable GOPs. That suggests an obvious idea: use short lookahead normally and request more only around cuts. Even if we knew the class in hindsight, that is slightly worse than fixed k equals five, because stable GOPs also gain from five frames. And once you count the detector, it gets worse: to know whether a cut lies in the next five frames, a causal detector has to read 4.5 frames ahead on average, 6.1 with flash rejection. That is as many future frames as just using k equals five. These are frame counts in our detector model, not measured latency. Now Aayush will show where RL beats this controller.


# Aayush

## Slide 15: The RL and imitation methods we used

(about 1 minute). Thanks, Ahhana. Before the results, the learning methods we used. Behaviour cloning is plain supervised learning: copy an expert’s action given the state. It is quick, but once the copy makes a small mistake it reaches states the expert never showed it, and errors compound. DAgger fixes that by running the student, asking the expert what it would have done in the states the student actually visited, and retraining on those. PPO is the standard actor-critic policy-gradient method; its clipped update keeps every new policy close to the previous one, which makes training stable. CQL, conservative Q-learning, is offline RL: it learns from a fixed dataset, here the search’s transitions, and is pessimistic about actions the data never tried. And Lagrangian PPO handles constraints: a multiplier acts as a price for going over budget, and it rises while the constraint is violated; the PID version sets that price with a feedback controller.

## Slide 16: R3: three parts that only work together

(about 1 minute). That controller turned out to be a very hard baseline. Every learner that had to set the QP on its own, behaviour cloning, CQL followed by PPO, Lagrangian PPO, stayed below it, mostly because they spend their capacity repairing the budget. What finally worked, which we call R3, has three parts. First, a strong base: the controller sets the QP, and the policy only adds an offset between minus six and plus six, with a hard cap on bits. Second, an imitation start: we clone the plans of the offline search, which tries about 600 real encodes per GOP. Third, PPO fine-tuning, with overshoot priced exactly as in the metric, 0.17 dB per percent. We also train only the critic for the first 20 thousand steps, so random early advantages do not destroy the cloned actor.

## Slide 17: Neither imitation nor RL alone beats the controller

(about 1 minute). Our proposal reviewer asked a sharp question: does RL interaction add anything beyond simply imitating the search? The answer is yes, but only together with the imitation start. Behaviour cloning alone loses badly at small lookahead, more than half a dB below the controller at k equals zero. That is consistent with covariate shift: once the cloned policy drifts, it reaches states the search never showed it, and it misses the budget. PPO from the standard initialisation never beats the controller at any lookahead. But PPO started from the cloned actor beats the same PPO from the standard start by about 0.1 dB at every k, and all those differences are significant. So at small k, PPO mostly repairs the drift of a poor imitation start; at large k the start is already good and PPO polishes it.

## Slide 18: R3 beats the controller on two test sets

(about 1 minute). Here is the headline. In one pre-registered pass on the test set, R3 beats the controller by 0.067 dB on x264 and 0.163 dB on x265, both significant. Because all our models were developed on the first dataset, the team then built test2: 93 new YouTube clips, 88 of them with scored GOPs, from uploaders not in our data, pre-registered before any score existed, and used only for evaluation. R3 replicates there: plus 0.044 on x264 and plus 0.187 on x265, with every seed positive. It also beats imitation alone by about 0.2 dB. The figure shows test2 by lookahead. The open diamonds are R3 models Ahhana trained at k equals zero and 29 for x264: they beat the controller too. Ahhana’s x265 models at zero and 29 also beat it on test2, in a check that was not pre-registered. One caveat: R3’s recipe was chosen on validation, which is why test2 is our clean check.

## Slide 19: It goes over budget half as often

(about 1 minute). How does R3 win? Splitting the score, on x264 mostly by landing the budget better; on x265 about half from that and half from better quality for the bits it spends. The controller goes over budget on more than half of the episodes; R3 on only 20 to 25 percent, on both test sets. Under our metric, going over costs two to three times more than going under. So the best strategy is to land slightly under, and that is exactly what PPO learned, about 1.5 percent under on average. We are careful about what we do not claim: the gain on scene-cut GOPs is not significant on x264, and R3 does not use lookahead better than the controller does. It is a better budget keeper with a learned correction on top of a strong rule. Sara will now take us to the stream level.


# Sara

## Slide 20: Splitting one budget across a stream

(about 1 minute). Thanks, Aayush. At the second level we zoom out from frames to GOPs. A stream of eight GOPs shares one budget, as in on-demand encoding. At each step the controller chooses the next GOP’s QP as an offset on a causal model. The baseline is a remaining-budget rule: it spends what is left in proportion to the predicted cost of what is coming, with a safety margin and a prior weight. Our learners are behaviour cloning followed by PPO, and PID-Lagrangian PPO, which targets an over-budget rate directly. We test on two kinds of streams: single-clip streams, where all GOPs come from one video, and mixed streams, where the content changes from GOP to GOP.

## Slide 21: Each rule is good at different streams

(about 1 minute). We found that how you tune this rule matters a lot, so we report two tunings, both on validation. Rule A is tuned on single-clip streams, our pre-registered population. It learns to ignore the prior and trust the stream’s own coded GOPs, and it plans to spend the whole budget. Rule B is tuned on all streams. It blends a prior worth three to six GOPs and keeps a two percent margin. Rule A is a bit better on single-clip streams, because inside one video the first GOPs predict the rest. On mixed streams the same choice misleads it: it overspends on a third of the x264 streams and scores 0.26 to 0.38 dB lower. And if we use a content-blind ladder budget instead of the clip-level one, its single-clip edge mostly disappears, so part of that edge came from the budget fitting the clip.

## Slide 22: RL beats each rule where that rule is weak

(about 1 minute). So how does RL compare? Against rule A on single-clip streams, our pre-registered primary comparison, RL does not win: minus 0.05 on x264 and plus 0.07 on x265, neither significant. We report that as a negative result. But rule A pays for its single-clip tuning on mixed streams, where RL beats it by about 0.6 dB. Against rule B, the rule tuned for all streams, RL is ahead on single-clip streams too, significantly on x265, and by 0.22 to 0.33 dB on mixed streams. The key point is that no single setting of the rule wins on both kinds of stream: one tuning is good inside a clip, the other across content changes. RL learns to handle both, so it beats each rule exactly where that rule is weak.

## Slide 23: PID-Lagrangian PPO sets its own price

(about 1 minute). Operators also care how often a stream goes over budget, so we trained PID-Lagrangian PPO, a constrained RL method where a PID controller adjusts the Lagrange multiplier on the over-budget constraint. It found an overshoot price of 0.36 to 0.48 by itself, close to the 0.34 we had picked by hand. Against rule B re-tuned on validation, with its margin set on validation to match the policy’s over-budget rate, it wins by about 0.21 to 0.26 dB on x264 and 0.24 to 0.27 on x265, all significant, and RL’s edge grows as the reliability requirement tightens. Finally, lookahead over two future GOPs is worth about a quarter of a dB in PSNR at this level, for the rule and RL alike, and RL’s edge over the rule is already present without it. Pavneet will now add the network.


# Pavneet

## Slide 24: Bits must also cross a varying network

(about 1 minute). Thanks, Sara. At the third level, the bits also have to leave through a network. The encoder produces one GOP per second, and it goes into a sender queue. The queue drains through a channel whose rate changes over time: either a standard AR(1) model, where each second’s rate is correlated with the last, or real 4G and LTE throughput recordings. The queue can hold at most one second of video. If it overflows, the excess counts as stall time, and the score loses 0.5 dB for every percent of the stream spent stalled. Strictly, this is a sender-side proxy: we do not model the viewer’s playback buffer. The budget comes from a fixed bitrate ladder fitted on training clips, the same for every stream, and the policies see the first-pass costs of the next two GOPs.

## Slide 25: Each controller picks one QP per GOP

(about 1 minute). These are the live controllers. vbv2 is our best hand-designed rule: it estimates the channel rate, lowers its target when the channel is volatile, and adds a term that keeps the queue in a safe range; its five parameters were tuned on validation over a wide grid. MPC, model-predictive control, simulates the queue a few GOPs ahead over 64 sampled channel paths and picks the QP offset with the best predicted score. ppo_v2 is PPO acting as a residual on vbv2. il is imitation learning: we compute a hindsight oracle, which knows the future channel and content and finds a very good QP plan with dynamic programming and local search, and the student learns it with DAgger. il_ppo then fine-tunes that student with PPO. We also compare with the encoder’s own rate control run over the whole stream.

## Slide 26: Oracle imitation + PPO beats tuned buffer rules

(about 1 minute). Here the picture changes. Our best learner, which we call il_ppo, first imitates a hindsight oracle, a dynamic program that knows the future channel and content, using DAgger, and then fine-tunes with PPO. It beats our best hand-designed buffer rule, vbv2, tuned on a wide grid, in all four settings: by 0.66 and 0.45 dB on the AR(1) channel and 0.34 and 0.25 dB on real LTE traces, all significant. On the AR(1) channel it also overflows the sender queue less, our stall proxy, 1.5 percent of the time versus 2.6 on x265; on the LTE traces it is about the same. Imitation of the oracle alone fails badly, because the oracle’s choices depend on a future the student cannot see. Rescored with VMAF, Netflix’s learned perceptual quality score from 0 to 100, on frames upscaled to 1080p, il_ppo still wins by 1.1 to 2.8 points in every setting.

## Slide 27: What the live result does and does not show

(about 1 minute 15 seconds). We also checked what this result does not show. First, to train and score thousands of streams, we looked up bits and PSNR from encodes measured in advance. Re-encoding the QPs the policies chose with the real encoder gives exactly the same scores, so that shortcut does not change any number. Second, the fairest live baseline is the encoder’s own rate control, run over the whole stream with a VBV buffer and a target we tuned on validation. Against it, RL does not win: there is no significant difference in most settings, and the encoder wins on x264 with the AR(1) channel. The reason is granularity: the encoder adjusts the QP of every frame, while our policies choose one QP per GOP. So RL beats hand-designed buffer rules, but not yet the encoder, and letting RL steer the encoder is the obvious next step. Third, the hindsight oracle, which knows the future channel and content, is about two to three dB above the best rule, and il_ppo closes only a quarter to a third of that gap on the AR(1) channel and about a tenth on real LTE traces. Part of that gap can never be closed live, because it needs the future. Finally, our live policies also look two GOPs, two seconds, ahead in the content, which is delay on top of the one-second queue; and VMAF agrees with PSNR on the live ranking but not on every stream-level comparison.

## Slide 28: Where RL helped, and why

(about 1 minute). Putting the three levels together, RL helped under four conditions. First, when it works on top of a strong base. R3 only adds an offset to the tuned controller’s QP, so the controller keeps it on budget and RL learns small corrections; that gave 0.04 to 0.19 dB on two test sets. Second, when it starts from imitation. The same PPO is 0.10 to 0.14 dB better when it starts from a copy of the search than from scratch: copying gives a good first policy, and PPO repairs the drift that copying causes. Third, when the decision has a long horizon and a state that is hard to describe by hand: a queue and a varying channel in the live setting, or content that changes inside a stream. That is where the largest gains are, up to two thirds of a dB. And fourth, when there is a reliability target: constrained PPO learns its own price for going over budget and beats a rule tuned to the same over-budget rate.

## Slide 29: Where a tuned rule was enough, and why

(about 1 minute). And here is where a tuned rule was enough. When the structure is simple, like a stream cut from one video, the first GOPs predict the rest, and a rule tuned for that is as good as RL. When a learner has to set the QP entirely by itself, as with behaviour cloning, offline RL followed by PPO, or plain PPO, it never beat the controller, because most of what it learns is how to hit the budget, which the controller already does. When a student only imitates a teacher that sees the future, it fails: the oracle’s choices depend on information the student does not have, so the copy goes over budget on about a fifth of streams. And in the live setting, the encoder’s own frame-level rate control is as good as our per-GOP RL in most settings.

## Slide 30: PAVNEET · CONCLUSION: OUR THREE ANSWERS

(about 1 minute). To close, our three answers. First, how much lookahead does rate control need? Inside a GOP, two to five frames, 67 to 167 milliseconds, capture almost all of its value; more frames add at most a hundredth of a dB, and looking further only around scene cuts barely saves any frames once you count the detector. That holds with the encoders’ MB-tree and adaptive quantization turned off. Second, can a single-pass learned policy beat a well-tuned controller? Yes, but only when it imitates the offline search and is then fine-tuned with PPO on top of the controller; that is R3, which gains 0.04 to 0.19 dB on two independent test sets. The search itself, which sees the whole GOP, is still about 0.3 dB ahead. Third, where does RL help most? Where hand-written rules have the least structure to exploit: on the live channel, oracle imitation plus PPO beats tuned buffer rules by a quarter to two thirds of a dB. It does not yet beat the encoder’s own frame-level rate control, which is our next step. Thank you, and we are happy to take questions.
