---
title: "Stability and Robustness: Optimal Is Not Enough"
date: 2026-11-26
author: Joose Rajamäki
tags: [logistics, optimization, operations]
description: Why a logistics plan that keeps reshuffling is almost worthless no matter how optimal it is? What instability does to everyone involved, and how to buy stability and robustness through the cost function?
---

# Stability and Robustness: Optimal Is Not Enough

Optimality is of course nice, but in the real world there's a constant stream of events that invalidates your results.
Customers place new orders and ask to change the delivery times of old ones.
Every delivery agent (whether a human or an autonomous vehicle) is moving all the time.
Venues (the restaurants, shops or warehouses where the goods are picked up) prepare the goods early or late.
Running logistics while disregarding these is like running on ice.
At some point you'll slip.

This post is about the two properties that matter alongside the cost of the routing: **stability** and **robustness**.
The literature on routing tends to judge algorithms on optimality, because optimality is a clean thing to measure.
However, a route that is optimal for the state of the world one minute ago is worth very little if the world has already moved on.
My experience is that stability and robustness are what actually let you build operations on top of the routing.

## Two Different Properties

**Stability** means that the plan does not change wildly from one optimization run to the next.
**Robustness** means that a small change in the situation produces only a small change in the plan.

They sound alike, but they answer different questions.
Stability is about the plan **holding still over time**.
Robustness is about the plan **not overreacting to a single perturbation**.
Both of them trade against raw optimality.

Neither of these is an exotic idea.
Control engineering has studied stability formally since [Lyapunov's work in 1892](https://en.wikipedia.org/wiki/Lyapunov_stability), and robust control is a whole field of its own.
Control engineers have spent more than a century keeping systems stable under perturbation, arguably with more emphasis than on optimality.
On the operations research side, the same concern goes under the name of **consistency** and is closely tied to the dynamic vehicle routing problem, where the plan is re-optimized as new information arrives.
A logistics system is in much the same position as a control system, and I think it deserves the same emphasis.

## The ETA That Keeps Jumping

The clearest symptom of instability is the ETA that keeps jumping around.
The customer is told one arrival time, then another, then a third.
None of them was wrong at the moment it was shown.

![ETA trajectory under a stable and an unstable plan](./images/eta_stability.png "ETA trajectory under a stable and an unstable plan")

Each time we optimize we recompute the ETA of a task.
Under an unstable plan the ETA jumps from run to run.
Under a stable plan it drifts smoothly towards the actual arrival.
Both end up at the same place.

Notice that the unstable plan isn't necessarily less [accurate](https://en.wikipedia.org/wiki/Accuracy_and_precision), only less precise.
Its jumps can be scattered evenly around the actual arrival.
The problem is not that the ETA is inaccurate; the problem is that it is **unreliable**.
An accurate but unreliable estimate is almost as useless as an inaccurate one, and it erodes trust just as fast.
[xkcd 612](https://xkcd.com/612/) captures the experience perfectly: fifteen minutes, then six days, then thirty seconds.
Nobody plans their evening around an ETA that has moved five times in the last ten minutes.

## Instability Spreads to Everyone

The customer is only the most visible victim.
Everyone who builds on the plan pays for its instability.

The **agents** cannot count on what you tell them.
When their tasks keep changing, the result is frustration and confusion among those doing the deliveries.
It also creates inefficiencies, with agents waiting around when they should already be on the move.

The **venues** suffer as well.
You agree a pickup time with a venue so that the goods are packed and waiting.
If that time keeps moving, the venue cannot organize its preparation of the orders.
Either the agent waits for the goods, or the goods pile up waiting for the agent.

Instability also cheapens **commitment**.
At some point you lock a plan: you assign the task to an agent, and you reserve lead time for the venue to pack the goods.
Locking a plan is only meaningful if the plan is stable enough to be worth locking.
If the results keep changing wildly, the only way to make a plan stick is to lock it early and pay for that certainty in wasted future routing opportunities.

## One Small Change, Dozens of Moved Routes

Robustness is about proportion.
The events at the start of this post are not all equal.
A single new order, or a single agent reporting a new location, is a small perturbation.

In a non-robust system, that one small change can reshuffle the routes of dozens of unrelated agents.
The optimizer found a slightly cheaper global arrangement, and that arrangement happens to touch everything.
That is technically a better solution.
Operationally it is a disaster.
Every agent whose route moved now has to be re-informed, and every ETA that shifted has to be re-communicated.

A robust system **localizes the effect of a change** to the part of the plan that the change actually concerns.
A new order in the north of the city should not move a delivery in the south.

Hard constraints are a common source of non-robustness.
A constraint is either satisfied or it isn't, so a tiny change that pushes something just across a limit can flip the solution to a completely different arrangement.
A preference expressed in the cost function changes smoothly instead, so a small change produces a small change in cost and usually a small change in the plan.

The two properties reinforce each other in practice.
A robust routing tends to be a stable one, because the stream of small events between optimization runs no longer sends ripples across the whole plan.

## Put the Price of Churn in the Cost Function

The lever for both properties is the same: the cost function.
The simplest step is to seed the optimizer with the previously communicated plan, so it starts from where you are rather than from scratch.
That helps, but it doesn't stop the optimizer from wandering off as soon as it finds something marginally cheaper.

So go one step further and make churn cost something.
Let $x$ be a candidate plan and $\hat{x}$ the plan you have already communicated.
Then optimize

$$C(x) = C_{\text{route}}(x) + \lambda \sum_{k=1}^{K} m_k(x, \hat{x})$$

where $C_{\text{route}}$ is the ordinary routing cost, $m_k$ is $1$ if the plan moves task $k$ away from what was communicated and $0$ otherwise, and $K$ is the number of tasks.
The weight $\lambda$ has a very concrete meaning: it is the price, in €, that you are willing to pay to not break a promise, assuming that $C_{\text{route}}(x)$ is also measured equivalently in €.

With this formulation, the optimizer only moves things when the improvement clearly justifies the disruption.
It trades a small amount of theoretical cost for a large amount of operational reliability.
Most importantly, it makes that trade **deliberately rather than by accident**.

## Measure the Churn

If you only measure the routing cost, you will only optimize the routing cost.
So I'd recommend measuring the churn explicitly, next to the cost:

- how many times a communicated ETA changed significantly,
- what fraction of tasks had changes in the plan between consecutive optimization runs.

These numbers are [skewed](./skew-in-logistics-and-optimization.md) just like everything else in logistics, so look at the percentiles rather than the averages.
Most orders will see no churn at all, and a few will see a lot.
Those few are to the customers who will surely remember.

Optimality is what you measure.
Stability and robustness are what everyone involved experiences in practice.
