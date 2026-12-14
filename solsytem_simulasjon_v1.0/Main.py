from Simulation import Star, Planet, Particle, PygameHandler, Simulation
import pygame
import random
from Vcal import Vector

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