import matplotlib.pyplot as plt

import math
import pygame
import random

from Vcal import Vector

# project todo list: 
# 1: add docstrings to all functions and classes. # DONE
# 2: add the capability to zoom in, out and pan. 
# 3: add the capability to change the speed of the simulation.
# 4: make a class for the simulation. ## DONE
# 5: make all the pygame stuff into a class. ## DONE
# 6: add physics subdivisions to make the simulation more accurate.
# 7: make the simulation more efficient.
# 8: add the capability to display information about the body that is right clicked. # DONE

G = 6.6743e-11 * 1e5
#G = 1
DT = 1000
C = 3e8
PI = math.pi

class Body(pygame.sprite.Sprite):
    def __init__(self, mass, radius, position, velocity=Vector(0,0), color=(255,255,255)) -> None:
        super().__init__()
        
        self.image = pygame.Surface((radius*2, radius*2))
        self.image.fill("Black")
        self.rect = self.image.get_rect(center = [position.components[0], position.components[1]])
        self.color = color
        pygame.draw.circle(self.image, color, (radius, radius), radius, 0)
        self.clicked = False
        self.blink = False
                    
        self.mass = mass
        self.radius = radius
        self.schwarschild_radius = 2 * G * self.mass / C**2
        
        self.position = position
        self.velocity = velocity
        self.acceleration = Vector(0,0)
        self.new_position = self.position
        
    def body_info(self):
        """
        returns information about the clicked body as a dictonary.
        """
        body_info = {
            "Type": self,
            "Mass": self.mass,
            "Radius": self.radius,
            "Position": str(round(self.position)),
            "Velocity": str(round(self.velocity)),
            "Acceleration": str(round(self.acceleration))
        }
        return body_info
    
    def update_pos(self):
        """
        Updates the position of the sprite to the nearest pixel.
        """        
        self.rect.center = (round(self.position.components[0]), round(self.position.components[1])) 
        
    def compare(self, other_body): 
        if (isinstance(self, Star) and isinstance(other_body, (Planet, Particle))) or (isinstance(self, Planet) and isinstance(other_body, Particle)):
            return True
            
        
    def update(self, body_list: list, varlet=True):
        """
        Animates the sprite by updating its position and velocity based on the acceleration. 
        """
        if self.clicked and not self.blink:
            self.image.fill("Black")
            self.blink = True
        else:
            pygame.draw.circle(self.image, self.color, (self.radius, self.radius), self.radius, 0)
            self.blink = False        
        self.acceleration = self.gravitate(self.position, body_list)
        
        # this is stupid. I have no idea why the verlet works this time, I have written it multiple times and it never worked.
        if varlet:  
            # this is the verlet method, it is more accurate but it is also slower.
            self.new_position = self.position + self.velocity * DT + 0.5 * self.acceleration * DT**2
            self.new_acceleration = self.gravitate(self.new_position, body_list)
            self.new_velocity = self.velocity + 0.5 * (self.acceleration + self.new_acceleration) * DT
            
            self.position = self.new_position
            self.velocity = self.new_velocity
        else:
            # this is the euler method, it is less accurate but it is faster.
            self.velocity += self.acceleration * DT
            self.position += self.velocity * DT
        self.update_pos()
        
    def gravitate(self, position, body_list: list):
        """
        Calculates the acceleration of the body based on the gravitational force of all other bodies in the list.
        """
        
        marked_body_list = []
        acceleration = Vector(0, 0)
        for body in body_list:
            if body != self:
                pos_diff = body.position - position
                distance = pos_diff.length()
                force = G * body.mass / (distance ** 2)
                if distance > self.radius + body.radius:
                    acceleration += force * pos_diff.normalize()
                else:
                    # this is not a good way to do this, but it works for now.
                    total_mass = self.mass + body.mass
                    self.position = (self.position * self.mass + body.position * body.mass) / total_mass
                    self.velocity = (self.velocity * self.mass + body.velocity * body.mass) / total_mass
                    self.mass = total_mass
                    if self.compare(body): 
                        marked_body_list.append(body)
                    else:
                        body.position = self.position
                        body.velocity = self.velocity
                        body.mass = total_mass
                        marked_body_list.append(self)
                        
        for body in marked_body_list:
            try:
                body_list.remove(body)
                body.kill()    
            except ValueError:
                pass
        return acceleration   
    
    def set_orbit(self, body):
        """
        Sets the velocity of the body to a velocity that would make it orbit around the given body.
        """
        # this calculates the distance between the two bodies as a vector and the distance as a scalar.
        pos_diff: Vector = body.position - self.position
        distance = pos_diff.length()
        
        # this calculates the orbital velocity of the body and the direction of the velocity to make it orbit around the given body.
        orbital_velocity = (G * body.mass / distance)**0.5
        direction = Vector(-pos_diff.components[1], pos_diff.components[0]).normalize() 
               
        # this sets the velocity of the body to the orbital velocity in the direction calculated above.
        self.velocity = orbital_velocity * direction + body.velocity
    
    def kinetic_energy(self):
        """
        returns the kinetic energy of the body.
        """
        return 0.5 * self.mass * self.velocity.length()**2

    def potential_energy(self, other_body): 
        """
        returns the potential energy between this body and another body.
        """
        distance = (self.position - other_body.position).length()
        return -G * self.mass * other_body.mass / distance
    
class Particle(Body):
    def __init__(self, mass, radius, position, velocity=Vector(0, 0), color=(255, 255, 255)) -> None:
        super().__init__(mass, radius, position, velocity, color)
        # same as body

class Planet(Body):   
    def __init__(self, mass, radius, position, velocity=Vector(0, 0), color=(255, 255, 255), has_atmosphere=False) -> None:
        super().__init__(mass, radius, position, velocity, color)
        self.has_atmosphere = has_atmosphere
        # same as body
        # todo: add features like atmosphere, moons, rings, etc.
    def update(self, body_list: list):
        super().update(body_list)
        if self.has_atmosphere:
            pygame.draw.circle(self.image, (0, 0, 255), (self.radius, self.radius), self.radius + 1, 1)
            
           
class Star(Body):
    def __init__(self, mass, radius, position, velocity=Vector(0, 0), color=(255, 255, 255)) -> None:
        super().__init__(mass, radius, position, velocity, color)
        # same as body
        # todo: add features like color based on temperature, solar flares, etc.
    
class Simulation:
    def __init__(self, body_group):
        self.body_group = body_group
        self.body_list = list(self.body_group)
        
    def update(self, new_body_list=None):
        """
        Updates the position and velocity of all bodies in the list.
        """
        if new_body_list:
            self.body_list = new_body_list
        for body in self.body_list:
            body.update(self.body_list)
            
    def calculate_energies(self):
        """
        returns the total kinetic and potential energy of the system.
        """
        total_kinetic_energy = 0
        total_potential_energy = 0

        for body in self.body_list:
            total_kinetic_energy += body.kinetic_energy()
            
            for otherbody in self.body_list:
                if otherbody != body:
                    total_potential_energy += body.potential_energy(otherbody)
        
        return total_kinetic_energy, total_potential_energy

    def find_nearest_sprite(self, pos, threshold=None):
        """
        Returns the sprite in the list that is closest to given pos, and optionaly check if its whithin a given threshold.
        """
        # this is a list comprehension that calculates the distance between the given position and the position of every sprite in the list.
        distances = [(sprite.position - Vector(*pos)).length() for sprite in self.body_list]
        # this finds the index of the minimum distance in the list.
        val, idx = min((val, idx) for (idx, val) in enumerate(distances))
        if threshold is None:
            return self.body_list[idx]
        elif val < threshold:
            return self.body_list[idx]
        return None

    def find_most_influential_body(self, mouse_pos):
        """
        returns the body in the list that has the most influence on the given mouse position.
        """
        max_force = 0
        max_body = None

        for body in self.body_list:
            pos_diff = Vector(*mouse_pos) - body.position
            distance = pos_diff.length()
            force = G * body.mass / (distance ** 2)
            
            if force > max_force:
                max_force = force
                max_body = body

        return max_body
    
class PygameHandler:
    # this stupid self repeting, todo: find a better way to do this.
    def __init__(self, simulation, sprite_group: pygame.sprite.Group) -> None:
        self.sim = simulation
        self.sprite_group = sprite_group
        self.body_list = list(self.sprite_group)
        self.body_list_changed = False 
        
        # this is for the pygame window
        pygame.init() 
        self.window_size = (1000, 1000)
        self.window = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        # this is for the background
        self.background = pygame.Surface(self.window_size)
        self.background.fill("Black")
        self.background_rect = self.background.get_rect(center = (500, 500))

        # this is for the user input
        self.base_font = pygame.font.Font(None, 32)
        self.user_text = "1" 
        self.input_rect = pygame.Rect(20, 20, 140, 32)
        self.input_color_active = pygame.Color('lightskyblue3') 
        self.input_color_passive = pygame.Color('darkblue') 
        self.input_color = self.input_color_passive
        self.active_user_input = False

        # this is for the display iformation about clicked body
        self.clicked_body = None
        self.clicked_body_info = None
        self.info_rect = pygame.Rect(self.window_size[0]-200, 0, 200, 16)
        
        # this is for the matplotlib graph
        self.fig, (self.kinEn_graph, self.potEn_graph) = plt.subplots(2,1)
        self.kinEn_list, self.potEn_list = [], []
        
        # this is for the spawn mass
        self.sprite = None
        self.spawn_mass = 1
        
        self.pan_x = 0
        self.pan_y = 0

    def resize(self, event):
        """
        Resizes the window and the background.
        """
        self.window_size = event.size
        self.window = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self.background = pygame.Surface(self.window_size)
        self.background.fill("Black")
        self.background_rect = self.background.get_rect(center = (self.window_size[0]/2, self.window_size[1]/2))
        
        
    def wrap_text(self, font, max_width):
        words = str(self.clicked_body_info).split()
        wrapped_lines = []
        current_line = ""

        for word in words:
            # Check if adding the current word exceeds the maximum width
            if font.size(current_line + word + " ")[0] <= max_width:
                current_line += word + " "
            else:
                wrapped_lines.append(current_line)
                current_line = word + " "

        # Append the remaining text to the last line
        wrapped_lines.append(current_line)
        return wrapped_lines
    
    def display_clicked_body_info(self):
        """
        Displays information about the clicked body.
        """
        
        if self.clicked_body:
            font = pygame.font.Font(None, 16)
            line_height = font.get_linesize()
            self.text = self.wrap_text(font, self.info_rect.w)
            y = 0
            
            for line in self.text:
                rendered_text = font.render(line, True, (255, 255, 255))
                self.window.blit(rendered_text, (self.window_size[0]-200, y))
                y += line_height
    
    def display_user_input(self):
        pygame.draw.rect(self.window, self.input_color, self.input_rect)
        text_surface = self.base_font.render(self.user_text, True, (255, 255, 255))
        self.window.blit(text_surface, (self.input_rect.x + 5, self.input_rect.y + 5))
        self.input_rect.w = max(100, text_surface.get_width() + 10)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    self.kinEn_graph.plot(self.kinEn_list, label="Kinetic Energy", scaley="log")
                    self.kinEn_graph.set_yscale("log")
                    self.potEn_graph.plot(self.potEn_list, label="Potential Energy", scaley="log")
                    plt.show()
                    exit()
                    
            
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()    
                        
                    
                    if event.key == pygame.K_s:
                        mouse_pos = pygame.mouse.get_pos()
                        
                        new_body = Body(self.spawn_mass*3*10**-6, 3, Vector(*mouse_pos))
                        self.sprite_group.add(new_body)
                        self.body_list_changed = True
                        self.body_list = list(self.sprite_group)

                    if self.active_user_input:
                        if event.key == pygame.K_BACKSPACE:
                            self.user_text = self.user_text[:-1]
                        else:
                            self.user_text += event.unicode if event.unicode.isnumeric() else ""
                    else:
                        pressed = pygame.key.get_pressed()
                        if pressed[pygame.K_UP]:
                            self.pan_x += 1
                        if pressed[pygame.K_DOWN]:
                            self.pan_x -= 1
                        if pressed[pygame.K_LEFT]:
                            self.pan_y += 1
                        if pressed[pygame.K_RIGHT]:
                            self.pan_y -= 1
                            
                if event.type == pygame.VIDEORESIZE:
                    self.resize(event)
                                        
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for body in self.body_list:
                        body.clicked = False
                        
                    mouse_pos = pygame.mouse.get_pos()
                    if self.input_rect.collidepoint(mouse_pos):
                        self.active_user_input = not self.active_user_input
                    elif event.button == 3: # Right mouse button
                        if self.body_list != []:
                            self.sprite = self.sim.find_nearest_sprite(mouse_pos, 20)
                        if self.sprite:
                            self.sprite.clicked = not self.sprite.clicked
                            self.clicked_body = self.sprite
                    elif event.button == 1:  # Left mouse button
                        target_body = self.sim.find_most_influential_body(mouse_pos) if self.sprite is None else self.sprite
                        self.sprite = None
                        
                        new_body = Particle(self.spawn_mass*3*10**-6, 3, Vector(*mouse_pos))
                        new_body.set_orbit(target_body) if len(self.body_list) > 0 else None
                        self.sprite_group.add(new_body)
                        self.body_list_changed = True
                        self.body_list = list(self.sprite_group)
                        
            self.window.blit(self.background, self.background_rect)
            self.sprite_group.draw(self.window)
            
            pygame.display.set_caption(str(round(self.clock.get_fps(), 2)))
            if self.active_user_input:
                self.input_color = self.input_color_active
            else:
                self.input_color = self.input_color_passive
                
            self.clicked_body_info = self.clicked_body.body_info() if self.clicked_body else None
            self.display_clicked_body_info()
            
            self.display_user_input()
            self.spawn_mass = int(self.user_text) if len(self.user_text) > 0 else 1
            
            if self.body_list_changed:
                self.sprite_group.update(body_list=self.body_list)
                self.sim.update(new_body_list=self.body_list)
                self.body_list_changed = False
            else:
                self.sim.update()
            
            kinEn, potEn = self.sim.calculate_energies()
            self.kinEn_list.append(kinEn); self.potEn_list.append(potEn)

            pygame.display.update()
            self.clock.tick(60)

class SimulationPresets:
    """
    This class contains functions that create preset simulations.
    """
    def __init__(self) -> None:
        self.body_group = pygame.sprite.Group()
        
    def binary_star_system(self):
        """
        Returns a group of two stars orbiting each other.
        """
        star1 = Star(3*10**1, 10, Vector(0, 100), color="yellow")
        star2 = Star(3*10**1, 10, Vector(100, 0), color="yellow")
        star1.set_orbit(star2)
        star2.set_orbit(star1)
        self.body_group.add(star1)
        self.body_group.add(star2)
        return self.body_group
        
    def random_bodies(self, n):
        """
        Returns a group of n randomly generated bodies.
        """
        Star_list = []
        Planet_list = []
        for i in range(n):
            if i % 25 == 0:
                self.body_group.add(Star(3*10**1, 10, Vector(random.randrange(100, 900), random.randrange(100, 900)), color="yellow"))
                Star_list.append(self.body_group.sprites()[-1])
            if i % 5 == 0:
                new_body = Planet(3*10**-8, 5, Vector(random.randrange(100, 900), random.randrange(100, 900)), color="lightgreen" , has_atmosphere=True)
                new_body.set_orbit(Star_list[random.randrange(0, len(Star_list))])
                self.body_group.add(new_body)
                Planet_list.append(self.body_group.sprites()[-1])
            
            new_body = Particle(3*10**-11, 3, Vector(random.randrange(100, 900), random.randrange(100, 900)))
            if Star_list != []:
                new_body.set_orbit(Star_list[random.randrange(0, len(Star_list))])                       
            self.body_group.add(new_body)
        return self.body_group
            
def main():
    # preset simulations
    body_group = SimulationPresets().random_bodies(50)
    
    sim = Simulation(body_group)
    pygame_handler = PygameHandler(sim, body_group)
    pygame_handler.run()
    
if __name__ == "__main__":
    main()