# ![icon](assets/alert-redux-32px.png) Alert Redux

<!-- ha-marketplace:exclude-start -->

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)

<!-- ha-marketplace:exclude-end -->

A replacement alert system for Home Assistant, intended to take over from the
built-in `alert` integration, which is
[effectively deprecated](https://community.home-assistant.io/t/wth-are-alerts-not-configurable-through-the-ui/804195).
The design is in [docs/SPEC.md](docs/SPEC.md). For worked examples, from a first
alert to escalation and generators, see the
[cookbook on the wiki](https://github.com/arkane-systems/ha-alert-redux/wiki).

![The Alert Redux card, in Home Assistant's default light and dark themes](assets/screenshots/hero.png)

## Installation

Requires Home Assistant 2026.6 or later.

<!-- The Marketplace (from 2026.12) leaves out the parts between these markers,
     which say how to reach the Marketplace page its readers are already on. -->
<!-- ha-marketplace:exclude-start -->

### Marketplace or HACS

Alert Redux is in the HACS default catalog. From Home Assistant 2026.11, HACS is
built into Home Assistant as the **Marketplace** (Settings → Marketplace); on
earlier versions, install it through HACS.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=arkane-systems&repository=ha-alert-redux&category=integration)

Open Alert Redux with the button above (it opens the Marketplace on 2026.11 or
later, and HACS before that), or search for **Alert Redux** in the Marketplace or
HACS. Then:

<!-- ha-marketplace:exclude-end -->

1. Download Alert Redux and restart Home Assistant.
2. Add the integration:

   [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=alert_redux)

   or go to **Settings → Devices & Services → Add Integration** and add **Alert Redux**.

<!-- ha-marketplace:exclude-start -->

### Manual

Copy `custom_components/alert_redux/` into your Home Assistant `config/custom_components/`
directory, restart Home Assistant, and add the integration as above.

<!-- ha-marketplace:exclude-end -->

## Alerts

Each alert is an `alert_redux.*` entity, with one of these states:

| State | Meaning |
|---|---|
| `idle` | Not firing. |
| `active` | Firing, and not acknowledged. |
| `ack` | Firing, and acknowledged. |
| `latched` | Stopped firing without being acknowledged, and kept until it is (see [Keeping alerts until acknowledged](#keeping-alerts-until-acknowledged)). |
| `no_data` | Not firing, and its inputs are unavailable, unknown, or won't parse. |
| `disabled` | Disabled, or suspended until `disabled_until`: it can't fire. |

Its attributes show its configuration and current condition: `priority`,
`firing_since`, `fire_count`, who last acknowledged it, `subject_entity` (the entity
it's about), and so on.

To add an alert, go to **Settings → Devices & Services → Alert Redux → Add alert** and
choose its kind. Every alert has a name (which also sets its entity ID), a priority,
and optionally an icon, and can be made unacknowledgeable, or kept until
acknowledged.

Every alert can also have an **on message** and a **card message**, both templates.
The on message is sent when the alert starts firing (see
[Notifications](#notifications)); the card shows the card message if there is one,
and otherwise the on message. Leave both empty for the default, "{{ name }} is
firing." That's deliberately generic, so give real alerts a specific message.
Templates can use `name`, `subject_entity_name` (the subject entity's name, or else
the alert's), `subject_entity_id`, `entity_id`, `priority` (e.g. `warning`),
`priority_name` (e.g. "Warning", in Alert Redux's [language](#languages)), `icon`,
`fire_count`, `fire_data` (manual alerts), `trigger` (trigger and bus event
alerts), `duration` (e.g. "1 hour 5 minutes", in Alert Redux's language) and
`duration_seconds`, and entity states, e.g.
`Server room is {{ states('sensor.server_room') }} °C.` While an alert is firing,
the rendered messages are in its `message` and `display_message` attributes, and
they update as the entities they read change.

### Manual alerts

A manual alert is fired and dismissed by actions, e.g. from your automations. You can
choose whether the card should offer to dismiss it.

A manual alert can also **end by itself** after a duration, like an event alert:
turn on **End by itself after**, and optionally set the duration (otherwise it's
its priority's default event duration; see [Global defaults](#global-defaults)).
Firing it again while it's firing restarts the duration and adds to the fire
count, keeping the acknowledgement; the dismiss action still ends it early. The
card shows its progress bar, and it only sends reminders if its duration outlasts
the first reminder interval.

### Condition alerts: state, on/off, threshold, and template

These alerts fire by themselves while their condition holds, and stop when it ends:

- A **state** alert watches one entity, and fires while it's in a given state, e.g.
  `binary_sensor.back_door` is `on`. Targeting `unavailable` gives an "is offline"
  alert.
- An **on/off** alert turns on and off on separate criteria. Each side is a
  template, triggers, or both, and counts when it *becomes* true: "Garage
  intruder" can turn on when motion is detected and off only when the door is
  locked. An on side that's still true after the alert stops has to go false
  before it can fire again.
- A **threshold** alert fires while a value is above a maximum or below a minimum.
  The value is an entity's state, one of its attributes, or a template; each limit
  is a number or a template (e.g. `{{ states('input_number.max') }}`). The
  **hysteresis** is how far back inside the limits the value must come before the
  alert stops: "Server room hot" with a maximum of 30 and hysteresis 2 fires above
  30 °C and ends at 28 °C. The current value is in the `value` attribute.
- A **template** alert fires while a template renders true. The result has to be
  clearly true or false: anything else (an error, `unknown`, `none`, …) counts as no
  data, not as false.

All of them can have:

- an **extra condition**, a template that must also be true;
- **delay before firing** (`delay_on`): the condition must hold this long first.
  "Garage door left open" is a state alert with a 10-minute delay;
- **delay before ending** (`delay_off`): the condition must stay false this long
  before the alert stops firing, absorbing brief flickers;
- a **no-data grace period**; see below.

On/off delays need a template on their side, since triggers alone can't stay true
for the delay.

#### Missing data

When an alert's inputs are unavailable or unknown, it has no data. An alert that
isn't firing shows `no_data` until they return. An alert that *is* firing stays
`active` or `ack` for the grace period (10 minutes by default), with
`no_data_since` and `missing_inputs` showing what's wrong. A sensor that drops out
briefly doesn't end the firing or clear its acknowledgement. If the grace period
runs out, the firing ends.

After a restart, alerts wait in `no_data` for their inputs. Alerts that were firing
stay firing while they wait, and resume quietly if their condition still holds.

A state or threshold alert knows which entity it reads, so a missing one is always
no data. A **template** is judged by its result alone, since Alert Redux can't know
which of the entities it reads matter. Some common idioms turn a missing value into
an ordinary false, and hide it: `is_state('sensor.x', 'on')` is false while the
sensor is unavailable, and `| float(0)` turns `unavailable` into 0. To have a
template report missing data:

- use `| float` (or `| int`) **without a default**: it fails on a value that isn't
  a number, and a failing template is no data. For example,
  `{{ states('sensor.server_room') | float > 30 }}`;
- or check `has_value()` and render `none` when it's false:
  `{{ is_state('binary_sensor.window', 'on') if has_value('binary_sensor.window') else none }}`.

For a template, `missing_inputs` lists the entities Home Assistant saw it read
that are unavailable or unknown. Entities picked from a whole domain
(`states.sensor | …`) aren't listed, and one the template didn't reach (after an
error, or past an `and` that was already false) is listed once it's read.

Triggers have no missing data: a trigger fires or it doesn't. To hear about a
sensor that a trigger watches going offline, add a state alert on `unavailable`.

### Event alerts: trigger and bus event

These fire on a momentary occurrence, and stay firing for a **duration**:

- A **trigger** alert fires on any Home Assistant trigger, as in an automation.
- A **bus event** alert fires on an event type, optionally only when the event's
  data matches, e.g. `doorbell_pressed` with `button: front`.

Either can have a **condition**, a template checked when the trigger fires. If it
can't be judged (an error, `unknown`), the alert fires anyway and a warning is
logged, so a broken condition never silences it. Messages can use the trigger's
variables as `trigger`, as automations do: `trigger.to_state.state`, or
`trigger.event.data` for a bus event alert.

The duration is the alert's own, or else its priority's default (Emergency 60,
Critical 30, Warning 15, Notice 10, Informational 5 minutes; see
[Global defaults](#global-defaults)). Firing again while it's still firing restarts
the duration and adds to the fire count, but keeps the acknowledgement. An event
alert only sends reminders if its duration is longer than the first reminder
interval. Triggers start once Home Assistant has started (and after the startup
delay), so entities loading at startup don't fire them.

### Supersession

An alert can **supersede** other alerts: while it's firing, they don't send on or
reminder notifications, since it says all they would. The classic pair is *Back
Door Open*, a state alert, and *Back Door Left Open*, the same with a 10-minute
delay, which supersedes it: you hear that the door opened, and then that it was
left open, without reminders about it merely being open in between. Add the
alerts it supersedes in an alert's **Supersession** section.

- A superseded alert keeps its own state, firing or not; its `superseded_by`
  attribute lists the firing alerts superseding it, and on the card it folds under
  the alert that supersedes it. Supersession is transitive: if A supersedes B and B
  supersedes C, A supersedes C. The form refuses cycles.
- When an alert that something supersedes starts firing, its on notification
  waits a moment (the **supersession debounce**, half a second by default) in case
  an alert superseding it fires too. Its done notification is dropped only if the
  two stop firing together (within the **done window**, 5 seconds by default).
- **Propagation:** each relationship can pass on acknowledgements. When you
  acknowledge the superseded alert, the superseding one can be **acknowledged**
  too, or **snoozed** for a while, or left alone (the default). If it isn't firing
  yet, it's *pre-acknowledged*: it starts acknowledged (or snoozed) if it fires
  while the superseded alert stays acknowledged. Its `pre_acked_by` and
  `pre_snoozed_until` attributes show this. With *acknowledge*, acknowledging
  *Back Door Open* also covers *Back Door Left Open*; with *snooze* for an hour,
  *Left Open* still speaks up if you take that long.

### Generators

A **generator** makes one alert for each entity that matches its **targets**: the
same alert on every door lock, say, or every battery. Add one with **Settings →
Devices & Services → Alert Redux → Add generator**, choose the kind of alert it
makes (state, on/off, threshold, template, or alert state), and fill in the alert's
form as usual, with the **target** in place of the entity it watches.

Targets are chosen by labels, areas, domains, device classes, and an entity ID
pattern (`lock.*_door`): an entity must match every one you set, and any value
within each. Labels and areas count through the entity's device too. You can also
exclude entities. Diagnostic entities, such as battery levels, can be targets;
disabled and configuration entities can't, and nor can generated alerts. Update
entities can always be targets, although Home Assistant counts the ones that can
install as configuration entities.

As entities start and stop matching, their alerts are added and removed, e.g. a new
lock gets its alert as soon as it's added. When Home Assistant starts, generators
don't remove anything until the **generator startup grace** (5 minutes by default)
has passed, so entities from slow integrations don't make alerts come and go.

Each generated alert is about its target: it's the alert's `subject_entity`, and
every template (the messages and the buttons' actions included) gets `target`
(its entity ID) and `target_name`. The alert's name comes from an optional **name template**, by
default the target's name followed by the generator's ("Front Door Unlocked"), and
its entity ID from the target and the generator (`alert_redux.front_door_unlocked`).
If the target is renamed, its alert keeps its state and follows it. Generated
alerts are edited through their generator, and show it in `generated_by`.

A generator can also **supersede**: in its Supersession section, choose another
generator, and each of its alerts supersedes that generator's alert for the same
target (each door's *Left Open* over its *Open*), or choose a fixed alert, which
each of its alerts supersedes. Propagation works as for alerts. The admin card
marks generated alerts "generated".

A generator's **Area and labels** section gives all its alerts labels, and an area:
the area of the entity each is about (the default), or a fixed one. Saving the
generator updates the alerts it has made: the labels it adds or removes and the
area, but not what you set by hand.

Each generator also has a sensor, `sensor.alert_redux_generator_<name>`: the number
of alerts it has made, with the generator's name (`generator_name`), its `targets`,
those `alerts`, and any `problems`.
`alert_redux.refresh_generator` re-evaluates a generator's targets at once, for
debugging; they normally follow changes by themselves.

### Snoozing, disabling, and suspending

**Snoozing** acknowledges a firing alert for a while. If it's still firing when the
snooze runs out, it's `active` again (`snoozed_until` shows when), and a reminder is
sent straight away, unless its next scheduled reminder is less than 5 minutes off
(the **snooze-end window**; see [Global defaults](#global-defaults)). Reminders then
carry on from the original schedule. Snoozing an acknowledged alert gives it a new
end, sooner or later; acknowledging a snoozed alert keeps it acknowledged until it
stops firing. Unacknowledgeable alerts can't be snoozed.

**Disabling** turns an alert off, e.g. for maintenance: its state is `disabled`, and
it ignores its inputs until it's enabled again. A firing alert stops firing, and its
done message says it was disabled rather than resolved. Enabling it starts from
scratch: a condition alert waits for data, then evaluates as usual, `delay_on` and
all, so a condition that still holds fires anew. **Suspending** disables an alert
for a while, or until a time (`disabled_until`), and then enables it by itself.
Disabling, enabling, and suspending are for admins only.

### Keeping alerts until acknowledged

Some alerts matter even if they stop before anyone sees them: the freezer that was
warm for twelve minutes at 3 a.m., or a leak sensor that tripped three times
overnight and is dry now. Turn on **Keep until acknowledged** for those. When such
an alert stops firing without having been acknowledged, it doesn't go back to
`idle`: it's `latched`. It stays on the card, still reminding you, until someone
acknowledges it, by any of the usual routes.

- A firing that was acknowledged (or snoozed) before it ended ends as usual.
- If it fires again while latched, it's the same item: it's `active` again, with
  its on notification, and its fire count carries on, so the card can say "fired
  3×".
- Its reminders follow its schedule from when it first fired, and say how long ago
  it stopped. Snoozing a latched alert puts them off; it stays latched.
- A manual alert dismissed by a person isn't latched: they've seen it. One
  dismissed by an automation is.
- Disabling it, or turning the setting off, clears it.
- It counts as unacknowledged in the summary sensors, so a signal light stays on
  until it's acknowledged, and `sensor.alert_redux_latched` lists them. An **alert
  state** alert watching for `latched` can escalate one that's been left.

Snoozes and suspensions survive a restart; one that ran out while Home Assistant was
down ends as soon as it's back.

### Actions

| Action | Effect |
|---|---|
| `alert_redux.fire` | Fires a manual alert. Optional `data` is kept as `fire_data`. Firing an alert that's already firing adds to its fire count, and keeps its acknowledgement. |
| `alert_redux.dismiss` | Ends a manual alert's firing. (Other kinds end by themselves.) |
| `alert_redux.ack` | Acknowledges a firing alert. |
| `alert_redux.unack` | Removes the acknowledgement (and any snooze). |
| `alert_redux.snooze` | Acknowledges a firing alert for a `duration`. |
| `alert_redux.disable` | Disables an alert until it's enabled. Admin only. |
| `alert_redux.enable` | Enables a disabled or suspended alert. Admin only. |
| `alert_redux.suspend` | Disables an alert for a `duration`, or `until` a time (local time if it has no time zone). Admin only. |
| `alert_redux.press_button` | Runs one of an alert's custom buttons by its `label`, as the card does: only that button's action, as the user who calls it. |
| `alert_redux.refresh_generator` | Re-evaluates the targets of the generators whose sensors are given as `entity_id`. |
| `alert_redux.export` | Returns alert and generator definitions as response data (optionally only those of the `entity_id`s given). See [Exporting and importing](#exporting-and-importing). |
| `alert_redux.import` | Creates or replaces alerts and generators from definitions: `definitions`, `overwrite` (default off), `dry_run` (default off). Admin only. |

An action that doesn't apply to an alert's current state (such as acknowledging an
idle alert) does nothing.

```yaml
action: alert_redux.fire
target:
  entity_id: alert_redux.back_door_open
data:
  data:
    opened_by: keypad
```

### Exporting and importing

There is no YAML configuration, so `alert_redux.export` and `alert_redux.import` are
how alerts are copied between instances, kept under version control, or created by
a script. `export` returns the definitions of every alert and generator (or those
of the `entity_id`s you give; a generated alert gives its generator), and `import`
takes them back. The admin card has **Export** and **Import** buttons for the same
(YAML to copy or download; YAML or JSON in).

```yaml
format: alert_redux
version: 1
alerts:
  - id: 01M3D2A71TKEQW9ECF1G30J4TZ
    name: Garage Door Left Open
    kind: state
    priority: warning
    entity_id: cover.garage_door
    target_state: open
    delay_on: {hours: 0, minutes: 10, seconds: 0}
    notifier_groups: [Phone]
generators: []
```

- A definition is the alert's settings as stored, flattened (no form sections;
  anything left at its default is left out). Notifier groups, and generators named
  by other generators, are written by **name**, and turned back into this instance's
  groups on import; groups themselves aren't exported, so create them first.
- `id` is kept on import, so importing a file again, here or elsewhere, finds the
  same alerts. Without one (a file you wrote by hand), a definition matches the
  existing alert or generator of that name.
- **Nothing is half-imported.** Every definition is checked first, with the same
  checks as the forms, and if any is wrong, or would replace an existing alert
  without `overwrite`, nothing is imported and the error lists every problem.
  `dry_run` does the checks and says what would happen. A definition identical to
  the existing one is left as it is, so importing twice does no harm. An existing
  alert's kind can't be changed by an import.
- An alert's area and labels live in the entity registry and aren't exported.

#### Converting from the built-in `alert` or Alert2

[`tools/`](tools/README.md) has two scripts, `convert_alert.py` and `convert_alert2.py`,
that turn an `alert:` section, or Alert2 alerts (an `alert2:` block, one alert's
YAML as the Alert Manager card shows it, or, as best effort, Alert2's store of the
alerts made in its UI), into a file for `alert_redux.import`. They
report what has no equivalent. They aren't part of the integration: run them from a
checkout of this repository.

### Events

Every change fires an event. Each carries `entity_id`, `name`, `priority`, `kind`,
`old_state`, `new_state`, and `user_id` (for changes made by a user), and some carry
more:

| Event | Also carries |
|---|---|
| `alert_redux_fired` | `fire_count`; `fire_data` (manual) or `trigger_data` (trigger and bus event) |
| `alert_redux_ended` | `fire_count`, `duration_seconds`, `reason` (`resolved`, `dismissed`, `no_data`, or `disabled`) |
| `alert_redux_acked` | `pre_acked_by`, when acknowledged by supersession |
| `alert_redux_unacked` | |
| `alert_redux_snoozed` | `snoozed_until` |
| `alert_redux_snooze_expired` | |
| `alert_redux_disabled` | `disabled_until` (null when disabled indefinitely) |
| `alert_redux_enabled` | |
| `alert_redux_no_data` | `missing_inputs` |
| `alert_redux_data_restored` | `missing_inputs` (the inputs that were missing) |
| `alert_redux_superseded` | `superseded_by` |
| `alert_redux_created` | |
| `alert_redux_deleted` | |

Home Assistant's event triggers don't take wildcards, but they do take a list. To
listen for all of them:

```yaml
triggers:
  - trigger: event
    event_type:
      - alert_redux_fired
      - alert_redux_ended
      - alert_redux_acked
      - alert_redux_unacked
      - alert_redux_snoozed
      - alert_redux_snooze_expired
      - alert_redux_disabled
      - alert_redux_enabled
      - alert_redux_no_data
      - alert_redux_data_restored
      - alert_redux_superseded
      - alert_redux_created
      - alert_redux_deleted
```

When one change implies another, both fire: snoozing an active alert fires
`_snoozed` then `_acked`; a snooze running out fires `_snooze_expired` then
`_unacked`; disabling a firing alert fires `_ended` then `_disabled`.

#### Blueprint: React to Alert Redux alerts

[![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Farkane-systems%2Fha-alert-redux%2Fblob%2Fmaster%2Fblueprints%2Fautomation%2Falert_redux%2Freact_to_alerts.yaml)

An automation blueprint that runs your actions when alerts fire, end, or are
acknowledged. You choose the alerts by entity, label, or generator (or all of
them), a lowest priority, and which end reasons count. Your actions get the
alert's details as variables: `alert`, `alert_name`, `priority`, `message`,
`reason`, `duration`, `area`, `user`, and more (the blueprint's description lists
them all). Use it for anything a notifier group can't do, such as an email whose
subject says the alert has cleared. If it replaces one of the alerts' notifier
groups, take that group off the alerts.

Alert state is saved as it changes and restored after a restart.

### Summary sensors

Nine sensors summarise every alert, so glue needs to follow only one entity:

| Sensor | State |
|---|---|
| `sensor.alert_redux_highest_priority` | the highest priority among firing alerts, or `none` |
| `sensor.alert_redux_highest_unacked_priority` | the same, counting only unacknowledged (`active` or `latched`) alerts that aren't superseded |
| `sensor.alert_redux_firing` | how many alerts are firing (`active` or `ack`) |
| `sensor.alert_redux_active` | how many are unacknowledged (firing and `active`, or `latched`), not counting superseded alerts |
| `sensor.alert_redux_acknowledged` | how many are acknowledged |
| `sensor.alert_redux_superseded` | how many firing or latched alerts a firing alert supersedes |
| `sensor.alert_redux_latched` | how many are `latched`: stopped firing, not yet acknowledged |
| `sensor.alert_redux_no_data` | how many are missing data, including firing alerts in their grace period |
| `sensor.alert_redux_disabled` | how many are disabled or suspended (a diagnostic sensor) |

A superseded alert is hidden on the card and sends no notifications, so it doesn't
hold up the *unacknowledged* figures: acknowledging the alert you can see quiets a
signal light. `firing` and `highest_priority` still count it, and
`sensor.alert_redux_superseded` lists what is left out. (`active` plus
`acknowledged` can therefore be less than `firing`.)

Each count sensor lists the alerts it counts in its `entity_ids` attribute, and the
firing and active sensors also count each priority (`emergency: 0`,
`critical: 1`, …).

For example, a signal light that shows the most serious unacknowledged alert:

```yaml
triggers:
  - trigger: state
    entity_id: sensor.alert_redux_highest_unacked_priority
actions:
  - choose:
      - conditions: "{{ trigger.to_state.state == 'none' }}"
        sequence:
          - action: light.turn_off
            target:
              entity_id: light.signal
    default:
      - action: light.turn_on
        target:
          entity_id: light.signal
        data:
          color_name: >-
            {{ {'emergency': 'red', 'critical': 'orange', 'warning': 'yellow',
                'notice': 'green', 'informational': 'blue'}[trigger.to_state.state] }}
```

### Area and labels

An alert's **Area and labels** section sets its area and labels in the entity
registry, so they can be used by the card's scope and by anything else that picks
entities by area or label. It is an editor for the registry's values: editing an
alert shows what the registry has now (changes made on the entity's settings page
included), and saving writes your choices back, so removing a label there removes
it. For a new alert, the values are applied once, when it's created.

### The Alert Redux label

Every alert gets the label **Alert Redux** when it's created (alerts that existed
before 0.3.1 get it on upgrade). To show all your alerts' history in an Activity
(logbook) card, including alerts you add later, choose that label as the card's
target. If you remove the label from an alert, it isn't put back; if you delete the
label, it isn't recreated.

The Activity card shows each change of an alert's state, with who made it. Alert
Redux adds entries for what a state change can't show: snoozing (and until when), a
snooze running out, suspending (until when), being superseded (and by what), losing
data (and which inputs) and getting it back, and alerts being created and deleted.

The dots beside alert entries in an Activity card are always grey: Home Assistant's
frontend only colours those for its own built-in domains.

## Notifications

Alerts don't name notifiers directly. They send to **notifier groups**, which you
define in Alert Redux: **Settings → Devices & Services → Alert Redux → Add notifier
group**. A group can hold any mix of:

- **notify entities** (`notify.*` entities), which receive the message, and the
  title if they can show one;
- **legacy notify actions**, such as `notify.mobile_app_phone`. These can also take
  extra `data` (e.g. a mobile notification channel) and a `target`. Values in `data`
  can be templates, using the same variables as messages, e.g.
  `group: "{{ priority }}"`;
- a **persistent notification**.

Turn on a group's **loud** flag if its notifiers make a noise, such as speaker
announcements: quiet hours apply to loud groups (see [Quiet hours](#quiet-hours)).

An alert sends:

| Notification | When | Default message |
|---|---|---|
| **On** | It starts firing. | "{{ name }} is firing." |
| **Reminder** | On its reminder schedule, while firing and unacknowledged, or latched. | "{{ name }} is still firing ({{ duration }})."; latched, "{{ name }} stopped firing {{ duration }} ago and hasn't been acknowledged." |
| **Done** | It stops firing, even if acknowledged. | "{{ name }} stopped firing after {{ duration }}.", adding "It's kept until acknowledged." when it latched |

Each message can be replaced with your own template, in the alert's **Messages**
section. There, `duration` is how long the alert has been firing (or
fired, for the done message), `reason` is `on`, `reminder`, or `done`, and in the
done message `end_reason` is `resolved`, `dismissed`, `no_data`, or `disabled`.
`latched` is true in a latched alert's reminders (where `duration` is how long ago
it stopped) and in the done message of a firing that latched. The
default done message says when an alert stopped because its data was lost, or
because it was disabled.

Each notification's **title** (an email's subject line) is the alert's name, unless
you give it a title template of its own in the same section, with the same
variables as the messages. A **reminder title** left empty uses the on title; a
**done title** left empty uses the name, not the on title, so a done notification
never reads as firing. For example:

| Title | Template | Sent as |
|---|---|---|
| On | `Temp alert: {{ subject_entity_name }}` | Temp alert: Kitchen |
| Done | `Cleared: {{ subject_entity_name }}` | Cleared: Kitchen |

A title that fails to render falls back to the name. The card, and the throttling
and quiet-hours summaries, still name alerts by their names.

- **Which groups:** an alert uses the **default groups** unless you turn that off
  and choose its own; choosing none means it notifies nobody. If no default groups
  are set, alerts that rely on them send to the fallback, and a Repairs issue says
  so.
- **Reminders** follow a list of intervals in minutes, where the last one repeats.
  The default, `10, 20, 30, 60`, reminds at 10, 30, and 60 minutes, then hourly. An
  alert can have its own schedule, or none. Acknowledging stops reminders;
  removing the acknowledgement resumes them on the original schedule, counted from
  when the alert started firing. When a snooze runs out, a reminder is sent at once
  unless a scheduled one is due within the snooze-end window. A superseded alert
  sends no reminders while an alert superseding it is firing; one that falls due
  as such an alert is about to fire (its delay ends within the snooze-end window)
  waits for it, and is dropped if it fires, or sent late if it doesn't.
- **Firing again:** a manual or event alert fired while it's already firing sends
  its on message again, with the new `fire_count`, unless it has been acknowledged.
- **Restarts:** an alert that was firing resumes without a new on notification. A
  reminder that fell due while Home Assistant was down is sent when it's back.

### Throttling

An alert that flaps can be **throttled**: at most so many on notifications in any
window of so many minutes. The one that reaches the limit is marked "[Throttling
starts]", and later on and done notifications are held. Once the rate drops, one
summary says what happened, e.g. "[Throttling ends] Fired 7× while throttled, most
recently 12 minutes ago; stopped firing 3 minutes ago after 40 seconds." The alert's
state isn't affected, and reminders aren't throttled; for flicker in the state
itself, use a delay before ending. Each alert uses the default throttle (none
unless set in the options), its own, or none, in its **Throttling** section
(`throttled_since` shows when it's in force).

### Quiet hours

**Quiet hours** hold back notifications to **loud** groups for less important
alerts while a quiet-hours entity is on: a Schedule helper, say, or an
`input_boolean` your automations control. Set it in the options' **Quiet hours**
section, with a priority **threshold**: quiet hours apply to alerts below it
(Warning by default, so Notice and Informational alerts are held, and Warning and
above always get through). A loud group can have its own quiet-hours entity and
threshold, and quiet groups aren't affected.

Each loud group either **holds** its notifications until quiet hours end (the
default), or **softens** them: sends them anyway, with each legacy action's
**quiet-hours data** in place of its data (a silent notification channel, say).
Members with no quiet-hours data hold.

When quiet hours end, each alert that's still firing and unacknowledged gets one
reminder, with how long it's been firing, and the alerts that stopped firing
during the night are listed in one **Quiet hours summary** per group, with when
each started and stopped. A restart during quiet hours doesn't let notifications
through: loud groups hold until Home Assistant has started and can tell. A
quiet-hours entity that doesn't exist is raised as a Repairs issue.

### Replacing and clearing

On the mobile app and in persistent notifications, each alert's notifications
replace one another, so its reminder takes the place of its on message, and its
done message the place of its last reminder. When the alert is acknowledged
(or snoozed), its notification is cleared. Deleting an alert clears it too.

Mobile app actions (`notify.mobile_app_*`) do this automatically. For other legacy
actions that send to phones, such as a legacy notify group of them, set the
member's **Mobile app features**. Each legacy action member can also **keep the
notification when acknowledged**, or **clear it instead of showing the done
message**; the persistent notification has the same two settings. Notify entities
can't replace or clear: each notification arrives separately.

### Buttons

Mobile app notifications carry buttons: **Acknowledge** and **Snooze Alert** (for an
alert that can be acknowledged), after any of the alert's own. An alert's own
buttons, in its **Notifications and reminders** section, each have a label and an
action, e.g. *Close door* running `cover.close_cover` on the garage door. Tapping one
runs only that action, as the person who tapped it; it still works after the alert
has stopped firing. Turn on **Only from an unlocked phone** for anything
security-sensitive (iOS). Android shows at most three buttons, so the alert's own
come first. The done notification has no buttons.

A button's action can use the variables that describe its alert: `name`,
`entity_id`, `priority`, `icon`, `subject_entity_id`, and `subject_entity_name`, and for a
[generated](#generators) alert `target` and `target_name`. So a generator's
button can act on its own target, e.g. pressing the matching backup button:

```yaml
action: button.press
target:
  entity_id: "{{ target | replace('sensor.', 'button.') | replace('_backup_overdue', '_run_backup') }}"
```

The firing's variables (`fire_data`, `duration`, and so on) aren't given, since a
button can be pressed after the alert has stopped firing.

The Snooze Alert button snoozes for the alert's **Snooze button duration**, or else
the default from the integration's options (1 hour). It's named so as not to be
confused with the app's own *Snooze* options, which only snooze the notification on
the phone; the alert itself isn't snoozed.

The alert's own buttons are on the [card](#lovelace-card) too, defined once. Pressing
one there runs the same action (as you), through `alert_redux.press_button`; a button
marked **Only from an unlocked phone** asks you to confirm first. Give each button of
an alert its own label.

### iOS interruption levels

On an iPhone, the mobile app can let a notification through Focus and silent mode.
Alert Redux does this by priority, with no setting: the on and reminder
notifications of **Emergency** alerts are sent as `critical`, and **Critical** alerts
as `time-sensitive`. Done notifications and summaries aren't, and nor are
notifications softened by quiet hours.

- Critical notifications bypass Do Not Disturb and silent mode, and the app needs
  **Critical Alerts** allowed in iOS settings. Time-sensitive notifications are read
  aloud by Siri by default (on AirPods, say), which iOS settings can turn off. In
  testing, a Critical alert came through a Sleep Focus but not plain Do Not Disturb,
  which silences everything except what you allow (allow Home Assistant there if
  you want it to), while an Emergency alert came through both.
- Only mobile-app members are sent the level (`notify.mobile_app_*`), and Android
  ignores it.
- To pin a phone to a level whatever the priority, give its member `data` like
  `push: {interruption-level: active}`: a level you set yourself wins, and your
  other `push` options are kept.

### The alert's icon

A legacy action member can **Show the alert's icon**: its own icon, or else its
priority's. It's off by default, and set member by member, because the mobile app
uses it differently on each platform:

- **Android** shows it as the notification's status bar icon, instead of the Home
  Assistant icon.
- **iOS** makes the notification a *communication notification*, as if from a
  person: the icon is the sender's picture, and the title is the sender's name.
  A new notification then replaces an earlier one with the same title, even
  another alert's, instead of appearing beside it.

So a group with an Android phone and an iPhone can turn it on for the Android
phone's member only. Only Material Design icons (`mdi:…`) are sent, since the app
shows no icon at all for one it doesn't know. A `notification_icon` in the member's
own data wins, and member data can use the `icon` variable for anything else, e.g.
`notification_icon: "{{ icon }}"` only in its quiet-hours data.

### When a notifier fails

A notifier that's missing (e.g. its integration hasn't loaded yet) or fails is
retried, with increasing gaps, until the **retry timeout** (5 minutes by default).
Each notifier is retried on its own, a legacy action is retried as soon as it
appears, and pending retries survive a restart.

If a notification reaches none of the notifiers it was sent to, it goes to the
**fallback group**: a persistent notification, unless you choose a group of your
own. It isn't used for alerts set to notify nobody.

A legacy notify action that doesn't exist is raised as a Repairs issue naming its
group. Integrations are gradually replacing legacy actions with notify entities; if
one has, switch the group to the entity. The issue clears itself once the action
exists again or the group no longer uses it.

## Global defaults

The integration's **Configure** button sets:

- the default no-data grace period;
- an optional **startup delay**: how long to wait after Home Assistant starts before
  evaluating condition alerts and starting triggers;
- the **generator startup grace** (5 minutes by default): how long after Home
  Assistant has started generators wait before removing alerts whose targets are
  missing;
- the default notifier groups and reminder schedule;
- the fallback group, and the retry timeout;
- the **snooze-end window** (5 minutes by default): when a snooze runs out, a
  reminder is sent at once unless the next scheduled one is closer than this; and
  a superseded alert's reminder waits for a superseding alert due to fire within
  this long;
- the **Snooze button duration** (1 hour by default) for notifications' Snooze
  Alert buttons;
- the default **throttle** (none by default);
- the default event alert duration for each priority, also used by manual alerts
  that end by themselves;
- **quiet hours**: the quiet-hours entity, and the priority threshold below which
  they apply;
- **supersession**: the supersession debounce (0.5 seconds) and the done window
  (5 seconds).

## Lovelace card

The Alert Redux card is bundled with the integration: there is no separate frontend
install and no need to add a dashboard resource by hand. When the integration is set
up, it serves the card and registers it as a dashboard resource automatically. (On
YAML-mode dashboards, it is loaded app-wide instead.)

Add it to a dashboard as **Alert Redux** from the card picker, or in YAML:

```yaml
type: custom:alert-redux-card
title: Alerts # optional
snooze_durations: [15, 30, 60, 120, 240] # optional: the snooze menu, in minutes
areas: [workshop] # optional: only alerts in these areas (area IDs)
labels: [network] # optional: only alerts with one of these labels (label IDs)
hide_acknowledged: false # optional: start with acknowledged alerts hidden
priorities: [emergency, critical] # optional: start showing only these
```

The options can also be set in the card's visual editor.

![The Alert Redux card with a range of alerts, in the light and dark themes](assets/screenshots/main-card.png)

It shows one box per firing or latched alert, most important first: by priority,
then unacknowledged, latched, and acknowledged, then newest first. A latched alert
has a dashed border, says when it stopped and how many times it fired, and offers
Acknowledge and Snooze. Each is coloured by
priority. Emergency and Critical alerts glow (an unacknowledged Emergency pulses),
and Warning alerts have caution stripes; acknowledging an alert tones this down.
Each box shows the alert's icon, name, how long it's been firing, and its message,
with buttons to acknowledge it (or remove the acknowledgement), to snooze it and,
for manual alerts set as dismissable from the card, to dismiss it. **Snooze** opens
a row of durations below the buttons; a snoozed alert shows how long is left, and
its menu can also keep it acknowledged or unsnooze it. Event alerts have a bar
along the bottom that drains as their duration runs out. Click the icon or name for
the alert's details.

Alerts that have no data are listed in their own section at the bottom, with the
inputs they're missing. Disabled alerts aren't shown, only counted ("2 alerts
disabled"). When nothing is firing, the card says so.

An alert's own **buttons** (see [Buttons](#buttons)) are on its box too, before
the usual controls; one marked *only from an unlocked phone* asks you to confirm.

**Filters.** `areas` and `labels` set the card's **scope**: it shows only alerts in
one of those areas and with one of those labels (each, when set), so a room's page
can show just that room's alerts. Alerts outside the scope are left out of the whole
card, including the no-data list and the disabled count. Scope applies before
superseded alerts are folded under their superseders. Under the title, buttons
**hide acknowledged** alerts or show only some **priorities**, for changing while
you look at the card (`hide_acknowledged` and `priorities` set where they start);
the card says how many alerts they hide.

The priority colours can be changed from a theme, with `alert-redux-emergency-color`,
`alert-redux-critical-color`, `alert-redux-warning-color`, `alert-redux-notice-color`,
and `alert-redux-informational-color`.

### Admin card

The admin card lists **every** alert, grouped by priority, with its kind and state
(and when it started firing, when a snooze or suspension ends, which alert is
superseding it, and so on). It comes in the same install as the main card: add
**Alert Redux admin** from the card picker, or

```yaml
type: custom:alert-redux-admin-card
title: All alerts # optional
page_size: 20 # optional: alerts per page; unset shows them all
```

With `page_size`, the list is paged (still by priority, with each heading counting
the whole priority), and the card keeps its height on a short last page so the
dashboard doesn't rearrange itself.

Everyone gets, on each row, a **Summary** button: a text summary of the alert's
settings to copy (handy when setting up a matching alert), or its definition as
YAML. Everyone also gets **Export** (all definitions as YAML, to copy or download).
Admins also get, on each row, buttons to **edit**, **delete**, **disable** or
**enable**, and **suspend** it for 1 hour to a week or until a date and time, and
**Import**, **Add alert**, and **Add generator** above the list. A generator is
reached through its alerts, so generators that match no entities right now are
listed under the alerts, in **Generators with no alerts**, with the same Summary,
edit, and delete buttons.

![The Alert Redux admin card, in the light and dark themes](assets/screenshots/admin-card.png)

Adding and editing use the same forms as **Settings → Devices & Services → Alert
Redux**, shown in a dialog on the card (a generated alert edits and deletes its
generator). **Import** takes pasted YAML (or JSON) or a file; **Check** says what
would happen without changing anything. Notifier groups are still edited in Home
Assistant's own pages.

![The settings summary dialog](assets/screenshots/admin-summary.png)

### After installing or upgrading

Browsers load dashboard resources only when the page loads, so a newly installed or
upgraded card isn't used until you refresh the page. Until then, a dashboard may show
"Custom element not found", or the old card. Alert Redux raises a notification when
a new card version needs a refresh, and a card that's older than the integration
offers a **Reload** button. In the companion app, pull down to reload, or reset
the frontend cache from the app's own settings.

## Voice control

### Assist

Alert Redux adds its own voice commands to Assist, in English:

- "Acknowledge the back door alert" (or "ack …")
- "Unacknowledge the back door alert", or "remove the acknowledgement from …"
- "Snooze the back door alert", or "… for 30 minutes" (digits or words; without
  a duration, the alert's snooze button duration)
- "What alerts are firing?", "Are there any alerts?"

They work with the built-in agent and with LLM agents: an Assist pipeline
checks them before handing anything to its agent. LLM agents also get them as
tools, so "can you snooze whatever's beeping in the kitchen?" works too.

A name matches the alert's name or its aliases, ignoring case, "the", and a
trailing "alert"; part of a name works if only one alert has it. With no name
("acknowledge the alert"), the command acts only if exactly one alert fits, and
otherwise asks which. Voice only reaches alerts that are **exposed to Assist**.
Each alert is exposed once, when it's first added; unexpose one (Settings →
Voice assistants → Expose) and voice leaves it alone.

**Other languages.** The commands are intents, so you can give them sentences in
any language, in `custom_sentences/<language>/alert_redux.yaml`:

```yaml
language: de
intents:
  AlertReduxAcknowledge:
    data:
      - sentences:
          - "bestätige [den] [Alarm] {name}"
lists:
  name:
    wildcard: true
```

The intents are `AlertReduxAcknowledge`, `AlertReduxUnacknowledge`,
`AlertReduxSnooze` (also taking `minutes`), and `AlertReduxListFiring`.

**Speech-to-Phrase** recognises only sentences it was trained on, and can't learn
these, which name alerts with wildcards. Use another speech-to-text engine (such
as Home Assistant Cloud or Whisper) for voice commands, or type them.

### Alexa and Google Home

Neither can see alert entities, so an alert can have **proxies**, turned on in
its **Voice assistants** section:

- A **proxy switch**, named after the alert, which works like the old `alert`
  integration's entities: it's on while the alert is active (unacknowledged).
  "Alexa, turn off the back door alert" acknowledges it, "… turn on …" removes
  the acknowledgement, and "Alexa, is the back door alert on?" asks whether it
  needs attention. It turns off when the alert stops firing (unless it's latched:
  then it stays on until acknowledged), and can't be turned on while it isn't
  firing.
- A **snooze button**, "Snooze" and the alert's name, which snoozes the alert for
  its snooze button duration. Assistants show it as a scene: "Alexa, turn on
  Snooze back door alert", or "Hey Google, activate Snooze back door alert".

Alexa also shows a switch as a contact sensor, open while the switch is on, so an
**Alexa routine** started by it "opening" can announce an alert as it fires.

Proxies are exposed to Alexa and Google (through Home Assistant Cloud) when
they're made, and hidden from Assist, which has its own commands. If you link
Alexa or Google yourself rather than through Home Assistant Cloud, include the
proxies in its entity filter. They take their alert's area and labels, and go
when the option is turned off or the alert is deleted. When an assistant asks
for something that can't happen, such as turning a proxy on while its alert
isn't firing, it may still say "OK", but nothing changes, and the switch shows
the real state.

## Languages

Alert Redux's forms, options, actions, errors, Repairs issues, and entity names
follow your Home Assistant language. They're available in **English** and, from
1.4.0, **Italian**. The Italian translation was written with an AI model, not by a
native speaker; corrections are welcome as issues or pull requests.

The text Alert Redux writes itself (the default notification messages, the
`duration` and `priority_name` in messages, the notification buttons' labels,
the throttling and quiet-hours summaries, the logbook entries, and import
problems) is in one language for everyone, set by the option **Language for
notifications and messages**. It follows Home Assistant's language unless you
choose another, which suits a household that reads a different language from
the server's. It offers the languages Alert Redux has this text in: from 1.5.0,
English; Italian is coming. Anything a translation hasn't reached yet is
English.

`duration` and `priority_name` follow that language in your own messages too,
so `{{ duration }}` reads "1 ora 5 minuti" when it's Italian. To test a
duration or a priority in a template, use `duration_seconds` and `priority`,
which are the same in every language.

The cards are in **your own** language, the one in your Home Assistant profile,
and show dates and times by your profile's settings: 12 or 24 hours, the date
format, and your time zone or the server's. From 1.5.0 they can be translated;
for now that's English, with Italian coming, and the priorities, states, and
kinds already in Italian.

The voice commands stay English (see [Voice control](#voice-control) for adding sentences
in other languages).

The dropdowns inside list fields (a notifier group's member settings, an alert's
supersession relationships) follow Home Assistant's own language setting, not
your user profile's.

## Using Alert Redux from an AI agent

An agent with access to your Home Assistant (for example through
[HA-MCP](https://github.com/homeassistant-ai/ha-mcp)) can set up and manage
alerts for you. This repository includes an **agent skill** that teaches it how:
the configuration forms and their fields, the actions and events, building
automations and dashboards on alerts, troubleshooting, and good habits such as
testing quietly and checking what refers to an alert before deleting it.

In Claude Code, add this repository as a plugin marketplace and install the
plugin:

```text
/plugin marketplace add arkane-systems/ha-alert-redux
/plugin install alert-redux@alert-redux
```

For other agents that support [Agent Skills](https://agentskills.io), copy the
[`plugins/alert-redux/skills/alert-redux`](plugins/alert-redux/skills/alert-redux)
folder into the agent's skills directory.

## Acknowledgements

Alert Redux owes a great deal to two other projects, and thanks their authors:

- **[Alert2](https://github.com/redstone99/hass-alert2)**, by
  [redstone99](https://github.com/redstone99), which showed how much better
  alerting in Home Assistant could be. Many of Alert Redux's ideas began with
  Alert2's: the split between condition and event alerts, delays before an alert
  fires, on/off conditions that act on their edges, and throttling an alert that
  keeps firing until it calms down. Alert Redux is an independent integration
  with a different design, and isn't affiliated with Alert2; if Alert2's approach
  suits you better, it's well worth a look.
- **[weather_alerts_card](https://github.com/seevee/weather_alerts_card)**, by
  [seevee](https://github.com/seevee), whose look inspired the Alert Redux card's.

## License

MIT; see [LICENSE](LICENSE).
