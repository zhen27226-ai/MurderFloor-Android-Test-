import pathlib
import sys

root = pathlib.Path(sys.argv[1])
scene = root / "scenes/characters/zombie_head_rb.tscn"
if not scene.exists():
    raise SystemExit("Missing expected scene: " + str(scene))
s = scene.read_text(encoding="utf-8")
s = s.replace('[node name="ZombieHeadRB" type="CharacterBody3D" groups=["Zombies"]]',
              '[node name="ZombieHeadRB" type="RigidBody3D" groups=["Zombies"]]')
s = s.replace('path="res://scenes/characters/zombie_state_machine/attacking.gd" id="5_a2w2p"',
              'path="res://scenes/characters/zombie_state_machine/head_attacking.gd" id="5_a2w2p"')
s = s.replace('path="res://scenes/characters/zombie_state_machine/dying.gd" id="6_khlai"',
              'path="res://scenes/characters/zombie_state_machine/head_dying.gd" id="6_khlai"')
if 'type="RigidBody3D"' not in s or 'head_attacking.gd' not in s or 'head_dying.gd' not in s:
    raise SystemExit("ZombieHeadRB scene conversion did not apply cleanly")
scene.write_text(s, encoding="utf-8")

script = root / "src/characters/zombie_head_rb.gd"
script.parent.mkdir(parents=True, exist_ok=True)
script.write_text("""extends RigidBody3D
class_name ZombieHeadRB

signal died

@export var health: Resource
@export var moving_speed: float = 3.0
@export var attack_range: float = 1.5
@export var attack_damage: float = 1.0
@export var attack_cooldown_msec: int = 1000
@export var base_color: Color = Color(100.0 / 255.0, 150.0 / 255.0, 50.0 / 255.0)

var target: Node3D
var alive: bool = true
var last_attack_msec: int = 0
var attack_range_squared: float

@onready var nav_agent: NavigationAgent3D = $NavigationAgent3D
@onready var audio_player: Node = $AudioStreamPool

var sfx_attack: AudioStream = preload("res://assets/audio/zombie_attack.mp3")

func _ready() -> void:
	attack_range_squared = attack_range * attack_range
	if GameManager.player is Node3D:
		target = GameManager.player
	change_color(base_color)
	if health == null:
		push_warning("ZombieHeadRB has no Attribute health resource; using 1 HP.")
		return
	if health.get("maximum") == null:
		push_warning("ZombieHeadRB health resource is missing its maximum value.")

func _physics_process(_delta: float) -> void:
	if is_instance_valid(target):
		nav_agent.target_position = target.global_position
	# Keep NavigationAgent3D synchronized once per physics frame.
	nav_agent.get_next_path_position()

func hit(hit_info: HitInfo) -> void:
	if not alive or health == null:
		return
	var current_health := float(health.get("current"))
	var maximum_health := float(health.get("maximum"))
	current_health = clampf(current_health - hit_info.hit_value, 0.0, maximum_health)
	health.set("current", current_health)
	change_color(base_color * (current_health / maxf(maximum_health, 0.001)))
	if current_health <= 0.0:
		_on_death()

func change_color(color: Color) -> void:
	var mesh := get_node_or_null("HeadMesh") as MeshInstance3D
	if mesh:
		var material := StandardMaterial3D.new()
		material.albedo_color = color
		mesh.material_override = material

func target_in_range() -> bool:
	return is_instance_valid(target) and global_position.distance_squared_to(target.global_position) <= attack_range_squared

func attack() -> void:
	if not alive or not target_in_range():
		return
	var now := Time.get_ticks_msec()
	if now < last_attack_msec + attack_cooldown_msec:
		return
	last_attack_msec = now
	if audio_player and audio_player.has_method("play"):
		audio_player.play(sfx_attack)
	if target.has_method("hit"):
		var hit_info := HitInfo.new()
		hit_info.hit_value = attack_damage
		target.hit(hit_info)

func _on_death() -> void:
	if not alive:
		return
	alive = false
	collision_layer = 0
	collision_mask = 0
	freeze = true
	var state_machine := get_node_or_null("ZombieStateMachine")
	if state_machine and state_machine.has_method("transition_to"):
		state_machine.transition_to("Dying")
	died.emit()
	get_tree().create_timer(0.8).timeout.connect(queue_free)
""", encoding="utf-8")

movement = root / "scenes/characters/zombie_state_machine/head_rb_moving.gd"
movement.write_text("""extends State

var next_jump_msec: int
var mean_time_between_jumps_msec: int = 2000

func handle_input(_event: InputEvent) -> void:
	pass

func update(_delta: float) -> void:
	pass

func physics_update(_delta: float) -> void:
	if not is_instance_valid(owner) or not is_instance_valid(owner.target):
		return
	var next_location: Vector3 = owner.nav_agent.get_next_path_position()
	var direction_to_target: Vector3 = next_location - owner.global_position
	if direction_to_target.length_squared() < 0.0001:
		return
	var current_direction: Vector3 = owner.linear_velocity.normalized()
	var force_direction: Vector3 = direction_to_target - (1.0 - direction_to_target.dot(current_direction)) * current_direction
	force_direction = force_direction.normalized()
	var velocity_error: float = owner.moving_speed - owner.linear_velocity.length()
	var force: Vector3 = 30.0 * velocity_error * force_direction
	var additional_force := Vector3.ZERO
	if Time.get_ticks_msec() >= next_jump_msec:
		next_jump_msec = Time.get_ticks_msec() + int(randfn(mean_time_between_jumps_msec, 0.3 * mean_time_between_jumps_msec))
		additional_force += 20.0 * Vector3.UP
	owner.apply_central_force(force + additional_force)

func enter(_msg := {}) -> void:
	next_jump_msec = Time.get_ticks_msec() + int(randfn(mean_time_between_jumps_msec, 0.1 * mean_time_between_jumps_msec))

func exit() -> void:
	pass
""", encoding="utf-8")
print("Repaired ZombieHeadRB: rigid-body root, matching state scripts, and missing controller script.")
