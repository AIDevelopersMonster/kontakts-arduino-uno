/* AVR-05: baseline reconstructed from the lab transcript.
 * ATmega328PB, PB5, configured CPU clock 16 MHz.
 * Not the original archived source file. */
#define F_CPU 16000000UL
#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRB |= (1 << PB5);       // PB5: configure output
    while (1)
    {
        PORTB |= (1 << PB5);  // LED on
        _delay_ms(100);
        PORTB &= ~(1 << PB5); // LED off
        _delay_ms(900);
    }
}
